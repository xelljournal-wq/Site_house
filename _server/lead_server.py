#!/usr/bin/env python3
"""Приём заявок с сайта: POST /api/lead → сохранить на диск → доставить в MAX и/или на почту.

Только стандартная библиотека Python. Настройки — в /etc/vektor-leads.env:
  MAX_TOKEN=...          токен бота MAX (business.max.ru → чат-боты)
  MAX_USER_ID=...        кому писать (узнать: python3 lead_server.py max-whoami)
  MAX_CHAT_ID=...        либо id группового чата вместо MAX_USER_ID
  SMTP_USER=...@yandex.ru  ящик-отправитель
  SMTP_PASS=...          пароль приложения Яндекса (не обычный пароль)
  MAIL_TO=...            куда слать (по умолчанию = SMTP_USER)

Сайт показывает «Заявка отправлена» только если хотя бы один канал реально доставил.
Иначе отвечаем ошибкой, и сайт предлагает позвонить или написать в MAX.

Команды:
  python3 lead_server.py serve         запустить (так делает systemd)
  python3 lead_server.py max-whoami    показать id тех, кто писал боту
  python3 lead_server.py test          отправить тестовую заявку во все каналы
"""
import json
import os
import re
import smtplib
import ssl
import sys
import threading
import time
import uuid
import urllib.error
import urllib.request
from email.message import EmailMessage
from email.parser import BytesParser
from email.policy import HTTP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ENV_FILE = os.environ.get("LEADS_ENV", "/etc/vektor-leads.env")
DATA_DIR = os.environ.get("LEADS_DIR", "/var/lib/vektor-leads")
HOST, PORT = "127.0.0.1", int(os.environ.get("LEADS_PORT", "8787"))
MAX_API = "https://platform-api.max.ru"
MAX_BODY = 30 * 1024 * 1024
MAX_PHOTOS = 5
MAX_PHOTO = 8 * 1024 * 1024
IMG_TYPES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/heic": "heic"}
RATE = (6, 600)  # не больше 6 заявок с одного IP за 10 минут


def load_env():
    cfg = {}
    try:
        with open(ENV_FILE, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    cfg[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return cfg


def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- MAX
def max_req(cfg, method, path, body=None, raw=None, ctype=None, url=None, timeout=20):
    headers = {"Authorization": cfg["MAX_TOKEN"]}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    elif raw is not None:
        data = raw
        headers["Content-Type"] = ctype
    req = urllib.request.Request(url or MAX_API + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            txt = r.read().decode() or "{}"
            return r.status, json.loads(txt)
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(txt)
        except ValueError:
            return e.code, {"message": txt[:300]}


def max_upload_image(cfg, name, blob, ctype):
    st, j = max_req(cfg, "POST", "/uploads?type=image")
    if st != 200 or "url" not in j:
        raise RuntimeError(f"uploads: {st} {j}")
    bnd = uuid.uuid4().hex
    body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"data\"; filename=\"{name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n").encode() + blob + f"\r\n--{bnd}--\r\n".encode()
    st, j = max_req(cfg, "POST", "", raw=body, ctype=f"multipart/form-data; boundary={bnd}", url=j["url"], timeout=60)
    if st != 200:
        raise RuntimeError(f"upload: {st} {j}")
    return j


def max_send(cfg, text, photos=()):
    target = f"user_id={cfg['MAX_USER_ID']}" if cfg.get("MAX_USER_ID") else f"chat_id={cfg['MAX_CHAT_ID']}"
    atts = []
    for name, blob, ctype in photos:
        try:
            atts.append({"type": "image", "payload": max_upload_image(cfg, name, blob, ctype)})
        except Exception as e:  # фото не должно ронять заявку
            log("max photo failed:", e)
    body = {"text": text[:3900]}
    if atts:
        body["attachments"] = atts
    for attempt in range(6):
        st, j = max_req(cfg, "POST", f"/messages?{target}", body=body)
        if st == 200:
            return True
        if "attachment.not.ready" in json.dumps(j) and attempt < 5:
            time.sleep(1 + attempt)
            continue
        if atts and attempt == 0:  # не вышло с фото — шлём хотя бы текст
            log("max with photos failed:", st, j)
            body = {"text": text[:3800] + f"\n\n(фото: {len(atts)} шт., не прикрепились — лежат на сервере)"}
            atts = []
            continue
        raise RuntimeError(f"messages: {st} {j}")
    raise RuntimeError("messages: attachment not ready")


# ---------------------------------------------------------------- почта
def mail_send(cfg, subject, text, photos=()):
    msg = EmailMessage()
    msg["From"] = cfg["SMTP_USER"]
    msg["To"] = cfg.get("MAIL_TO") or cfg["SMTP_USER"]
    msg["Subject"] = subject
    msg.set_content(text)
    for name, blob, ctype in photos:
        main, sub = ctype.split("/", 1)
        msg.add_attachment(blob, maintype=main, subtype=sub, filename=name)
    host = cfg.get("SMTP_HOST", "smtp.yandex.ru")
    with smtplib.SMTP_SSL(host, int(cfg.get("SMTP_PORT", "465")), context=ssl.create_default_context(), timeout=30) as s:
        s.login(cfg["SMTP_USER"], cfg["SMTP_PASS"])
        s.send_message(msg)
    return True


def deliver(text, subject, photos):
    cfg = load_env()
    channels = []
    if cfg.get("MAX_TOKEN") and (cfg.get("MAX_USER_ID") or cfg.get("MAX_CHAT_ID")):
        channels.append(("max", lambda: max_send(cfg, text, photos)))
    if cfg.get("SMTP_USER") and cfg.get("SMTP_PASS"):
        channels.append(("mail", lambda: mail_send(cfg, subject, text, photos)))
    done = []
    for name, fn in channels:
        try:
            fn()
            done.append(name)
        except Exception as e:
            log(f"{name} failed:", e)
    if not channels:
        log("no delivery channels configured")
    return done


# ---------------------------------------------------------------- заявка
PHONE_RE = re.compile(r"^\+7[3-9]\d{9}$")
LABELS = [("service_name", "Работа"), ("stage", "Дом"), ("city", "Где"), ("qty", "Количество"), ("roof", "Кровля"), ("wall", "Стена"),
          ("estimate", "Ориентир"), ("comment", "Комментарий"), ("name", "Имя"), ("phone", "Телефон"),
          ("page", "Страница"), ("utm_source", "utm_source"), ("utm_campaign", "utm_campaign"),
          ("utm_term", "utm_term"), ("yclid", "yclid")]


def fmt_phone(p):
    d = p[2:]
    return f"+7 ({d[:3]}) {d[3:6]}-{d[6:8]}-{d[8:]}"


def lead_text(f, n_photos):
    lines = ["Новая заявка с сайта"]
    for k, label in LABELS:
        v = f.get(k)
        if v:
            lines.append(f"{label}: {fmt_phone(v) if k == 'phone' else v}")
    if n_photos:
        lines.append(f"Фото: {n_photos}")
    return "\n".join(lines)


def parse_multipart(ctype, body):
    msg = BytesParser(policy=HTTP).parsebytes(b"Content-Type: " + ctype.encode() + b"\r\n\r\n" + body)
    if not msg.is_multipart():
        raise ValueError("not multipart")
    fields, files = {}, []
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        fname = part.get_filename()
        data = part.get_payload(decode=True) or b""
        if fname is not None:
            files.append((name, fname, part.get_content_type(), data))
        else:
            fields[name] = data.decode("utf-8", "replace").strip()[:2000]
    return fields, files


hits, hits_lock = {}, threading.Lock()


def rate_ok(ip):
    now = time.time()
    with hits_lock:
        h = [t for t in hits.get(ip, []) if now - t < RATE[1]]
        if len(h) >= RATE[0]:
            hits[ip] = h
            return False
        h.append(now)
        hits[ip] = h
        return True


class Handler(BaseHTTPRequestHandler):
    server_version = "lead"

    def log_message(self, fmt, *args):
        pass

    def reply(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.rstrip("/") == "/api/lead/health":
            return self.reply(200, {"ok": True})
        self.reply(404, {"ok": False})

    def do_POST(self):
        if self.path.split("?")[0].rstrip("/") != "/api/lead":
            return self.reply(404, {"ok": False})
        ip = self.headers.get("X-Real-IP") or self.client_address[0]
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > MAX_BODY:
            return self.reply(413, {"ok": False, "error": "size"})
        body = self.rfile.read(n)
        if not rate_ok(ip):
            return self.reply(429, {"ok": False, "error": "rate"})
        try:
            f, files = parse_multipart(self.headers.get("Content-Type", ""), body)
        except Exception:
            return self.reply(400, {"ok": False, "error": "format"})

        # Ловушка для ботов: поле скрыто от людей. Боту отвечаем «ок», но никуда не шлём.
        if f.get("website"):
            log("honeypot", ip)
            return self.reply(200, {"ok": True})
        phone = f.get("phone", "")
        if not PHONE_RE.match(phone):
            return self.reply(422, {"ok": False, "error": "phone"})

        photos = []
        for i, (field, fname, ctype, data) in enumerate(files):
            if field == "photos" and ctype in IMG_TYPES and 0 < len(data) <= MAX_PHOTO and len(photos) < MAX_PHOTOS:
                photos.append((f"foto-{len(photos) + 1}.{IMG_TYPES[ctype]}", data, ctype))

        lid = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
        folder = os.path.join(DATA_DIR, lid)
        os.makedirs(folder, mode=0o700, exist_ok=True)
        for name, data, _ in photos:
            with open(os.path.join(folder, name), "wb") as fh:
                fh.write(data)

        text = lead_text(f, len(photos))
        subject = f"Заявка: {f.get('service_name') or 'сайт'} — {fmt_phone(phone)}"
        done = deliver(text, subject, photos)
        record = {"id": lid, "ip": ip, "ua": self.headers.get("User-Agent", "")[:300],
                  "fields": f, "photos": [p[0] for p in photos], "delivered": done}
        with open(os.path.join(folder, "lead.json"), "w", encoding="utf-8") as fh:
            json.dump(record, fh, ensure_ascii=False, indent=1)
        log("lead", lid, "delivered:", ",".join(done) or "NONE")
        if done:
            return self.reply(200, {"ok": True, "id": lid})
        return self.reply(502, {"ok": False, "error": "delivery", "id": lid})


def serve():
    os.makedirs(DATA_DIR, mode=0o700, exist_ok=True)
    log(f"listening on {HOST}:{PORT}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


def max_whoami():
    cfg = load_env()
    if not cfg.get("MAX_TOKEN"):
        sys.exit(f"Нет MAX_TOKEN в {ENV_FILE}")
    st, me = max_req(cfg, "GET", "/me")
    print("Бот:", me.get("name") or me, f"(@{me.get('username', '')})" if isinstance(me, dict) else "")
    st, j = max_req(cfg, "GET", "/updates?limit=100&timeout=5")
    seen = {}
    for u in j.get("updates", []):
        m = u.get("message") or {}
        s = m.get("sender") or u.get("user") or {}
        if s.get("user_id"):
            seen[s["user_id"]] = s.get("name") or s.get("first_name") or ""
        chat = (m.get("recipient") or {}).get("chat_id")
        if chat and (m.get("recipient") or {}).get("chat_type") == "chat":
            seen[f"chat:{chat}"] = "групповой чат"
    if not seen:
        print("Сообщений нет. Напишите боту в MAX любое сообщение и запустите снова.")
    for k, v in seen.items():
        print(("MAX_CHAT_ID=" + k[5:]) if str(k).startswith("chat:") else f"MAX_USER_ID={k}", "#", v)


def test():
    text = "Тестовая заявка: проверка доставки с сервера сайта. Отвечать не нужно."
    done = deliver(text, "Тест доставки заявок с сайта", [])
    print("Доставлено:", ", ".join(done) if done else "НИКУДА — проверьте настройки и журнал выше")
    sys.exit(0 if done else 1)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "serve"
    {"serve": serve, "max-whoami": max_whoami, "test": test}.get(cmd, serve)()
