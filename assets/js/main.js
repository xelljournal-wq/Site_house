(() => {
  "use strict";

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const cfg = window.SITE_CONFIG || {};
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------- Метрика: цели ----------------
     goal(name) — каждое событие; goalOnce(name) — один раз за визит страницы. */
  const sent = new Set();
  const goal = (name, params) => { try { if (typeof window.ym === "function") window.ym(114652723, "reachGoal", name, params); } catch (_) {} };
  const goalOnce = (name, params) => { if (sent.has(name)) return; sent.add(name); goal(name, params); };

  document.addEventListener("click", (ev) => {
    const g = ev.target.closest && ev.target.closest("[data-goal]");
    if (g) goal(g.dataset.goal, { from: g.className.split(" ")[0] || "link" });
  });

  /* ---------------- Контакты из config.js ---------------- */
  function applyContacts() {
    $$("[data-contact]").forEach((el) => {
      const t = el.dataset.contact;
      if (t === "phone" && cfg.phone) { el.href = `tel:${cfg.phone}`; el.textContent = cfg.phoneDisplay || cfg.phone; }
      else if (t === "phone-action" && cfg.phone) el.href = `tel:${cfg.phone}`;
      else if (t === "max" && cfg.max) el.href = cfg.max;
      else if (t === "hours" && cfg.hours) el.textContent = cfg.hours;
      else if (t === "avito" && cfg.avito) el.href = cfg.avito;
    });
    $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
  }

  /* ---------------- Шапка, навигация, док ---------------- */
  function initChrome() {
    const hdr = $("#hdr");
    const dock = $("#dock");
    const hero = $(".hero, .shero");
    const calc = $("#raschet");
    const links = $$(".nav__link").filter((a) => a.getAttribute("href").startsWith("#"));
    const secs = links.map((a) => document.getElementById(a.getAttribute("href").slice(1))).filter(Boolean);
    let ticking = false;

    const update = () => {
      ticking = false;
      const vh = innerHeight;
      hdr?.classList.toggle("is-scrolled", scrollY > 8);
      if (dock) {
        const past = hero ? hero.getBoundingClientRect().bottom < vh * 0.35 : scrollY > 300;
        let overCalc = false;
        if (calc) { const r = calc.getBoundingClientRect(); overCalc = r.top < vh * 0.7 && r.bottom > vh * 0.3; }
        dock.classList.toggle("is-on", past && !overCalc && !document.body.classList.contains("menu-open"));
      }
      const mid = vh * 0.35;
      const cur = secs.find((s) => { const r = s.getBoundingClientRect(); return r.top <= mid && r.bottom > mid; });
      links.forEach((a) => a.classList.toggle("is-active", !!cur && a.getAttribute("href") === "#" + cur.id));
    };
    addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    addEventListener("resize", update);
    update();
  }

  function initMenu() {
    const burger = $(".burger");
    const menu = $("#menu");
    if (!burger || !menu) return;
    const set = (open) => {
      burger.setAttribute("aria-expanded", String(open));
      burger.setAttribute("aria-label", open ? "Закрыть меню" : "Открыть меню");
      menu.classList.toggle("is-open", open);
      document.body.classList.toggle("menu-open", open);
      document.body.style.overflow = open ? "hidden" : "";
      $("#dock")?.classList.remove("is-on");
    };
    burger.addEventListener("click", () => set(burger.getAttribute("aria-expanded") !== "true"));
    $$("a", menu).forEach((a) => a.addEventListener("click", () => set(false)));
    addEventListener("keydown", (e) => { if (e.key === "Escape" && menu.classList.contains("is-open")) { set(false); burger.focus(); } });
    addEventListener("resize", () => { if (innerWidth >= 1100 && menu.classList.contains("is-open")) set(false); });
  }

  /* ---------------- Отзывы ---------------- */
  function initReviews() {
    const track = $("[data-reviews]");
    const tpl = $("#review-tpl");
    if (!track || !tpl || !Array.isArray(cfg.reviews)) return;
    cfg.reviews.forEach((r) => {
      const card = tpl.content.firstElementChild.cloneNode(true);
      const rating = Math.max(1, Math.min(5, Number(r.rating) || 5));
      const stars = $(".rv__stars", card);
      stars.setAttribute("aria-label", `Оценка ${rating} из 5`);
      $$("svg", stars).forEach((s, i) => { if (i >= rating) s.style.opacity = ".2"; });
      $(".rv__text", card).textContent = r.text || "";
      $(".rv__name", card).textContent = r.name || "Клиент";
      $(".rv__meta", card).textContent = [r.date, r.service].filter(Boolean).join(" · ");
      track.appendChild(card);
    });
    const prev = $("[data-prev]");
    const next = $("[data-next]");
    const step = () => { const c = $$(".rv__card", track); return c[1] ? c[1].offsetLeft - c[0].offsetLeft : track.clientWidth; };
    const sync = () => {
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
    };
    prev.addEventListener("click", () => track.scrollBy({ left: -step() }));
    next.addEventListener("click", () => track.scrollBy({ left: step() }));
    track.addEventListener("scroll", () => requestAnimationFrame(sync), { passive: true });
    track.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") { e.preventDefault(); track.scrollBy({ left: step() }); }
      if (e.key === "ArrowLeft") { e.preventDefault(); track.scrollBy({ left: -step() }); }
    });
    addEventListener("resize", sync);
    sync();
  }

  /* ---------------- Лайтбокс ---------------- */
  function initLightbox() {
    const dlg = $("#lightbox");
    const triggers = $$(".work__btn");
    if (!dlg || !triggers.length || typeof dlg.showModal !== "function") return;
    const img = $("[data-lb-img]", dlg);
    const cap = $("[data-lb-caption]", dlg);
    const count = $("[data-lb-count]", dlg);
    let i = 0, last = null;
    const show = (n) => {
      i = (n + triggers.length) % triggers.length;
      const t = triggers[i];
      img.src = t.dataset.full;
      img.alt = $("img", t)?.alt || "";
      cap.textContent = t.dataset.caption || "";
      count.textContent = `${i + 1} / ${triggers.length}`;
    };
    triggers.forEach((t, n) => t.addEventListener("click", () => { last = t; show(n); dlg.showModal(); document.body.style.overflow = "hidden"; goalOnce("photo_view"); }));
    dlg.addEventListener("close", () => { document.body.style.overflow = ""; last?.focus({ preventScroll: true }); });
    $("[data-lb-close]", dlg).addEventListener("click", () => dlg.close());
    $("[data-lb-prev]", dlg).addEventListener("click", () => show(i - 1));
    $("[data-lb-next]", dlg).addEventListener("click", () => show(i + 1));
    dlg.addEventListener("click", (e) => { if (e.target === dlg || e.target.classList.contains("lb__stage")) dlg.close(); });
    dlg.addEventListener("keydown", (e) => { if (e.key === "ArrowLeft") show(i - 1); if (e.key === "ArrowRight") show(i + 1); });
    let x0 = null;
    dlg.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    dlg.addEventListener("touchend", (e) => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1)); x0 = null; });
  }

  /* ---------------- Появление при прокрутке ---------------- */
  function initReveal() {
    if (reduced || !("IntersectionObserver" in window)) return;
    const els = $$(".sec__head, .prob, .svc, .work, .case__item, .step, .ct");
    const io = new IntersectionObserver((en) => en.forEach((x) => { if (x.isIntersecting) { x.target.classList.add("is-in"); io.unobserve(x.target); } }), { rootMargin: "0px 0px -8% 0px" });
    els.forEach((el) => { if (el.getBoundingClientRect().top > innerHeight) { el.classList.add("rv-in"); io.observe(el); } });
  }

  /* ---------------- Калькулятор и заявка ---------------- */
  const plural = (n, f) => f[(n % 10 === 1 && n % 100 !== 11) ? 0 : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20)) ? 1 : 2];
  const money = (n) => n.toLocaleString("ru-RU").replace(/ /g, " ") + " ₽";
  const digits = (s) => String(s || "").replace(/\D/g, "");
  const normPhone = (s) => { let d = digits(s); if (d.length === 11 && (d[0] === "8" || d[0] === "7")) d = d.slice(1); return d; };
  const fmtPhone = (s) => {
    let d = digits(s);
    if (d[0] === "8" || d[0] === "7") d = d.slice(1);
    d = d.slice(0, 10);
    let out = "+7";
    if (d.length) out += " (" + d.slice(0, 3);
    if (d.length >= 3) out += ")";
    if (d.length > 3) out += " " + d.slice(3, 6);
    if (d.length > 6) out += "-" + d.slice(6, 8);
    if (d.length > 8) out += "-" + d.slice(8, 10);
    return out;
  };

  async function shrink(file) {
    // Уменьшаем фото до 1600px по длинной стороне, чтобы заявка уходила быстро даже с мобильного интернета.
    if (!/^image\/(jpeg|png|webp)$/i.test(file.type) || file.size < 400 * 1024 || !("createImageBitmap" in window)) return file;
    try {
      const bmp = await createImageBitmap(file);
      const k = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
      const c = document.createElement("canvas");
      c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
      c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
      const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.82));
      return blob && blob.size < file.size ? new File([blob], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" }) : file;
    } catch (_) { return file; }
  }

  function initCalc() {
    const form = $("[data-calc]");
    if (!form) return;
    const box = form.parentElement;
    const data = JSON.parse($("#calc-data")?.textContent || "{}");
    const byId = Object.fromEntries((data.services || []).map((s) => [s.id, s]));
    const steps = $$("[data-step]", form);
    const prog = $$(".calc__progress li", form);
    const btnBack = $("[data-back]", form);
    const btnNext = $("[data-next]", form);
    const btnSubmit = $("[data-submit]", form);
    const status = $("[data-status]", form);
    const qty = $('[name="qty"]', form);
    const phone = $('[name="phone"]', form);
    const fileInput = $("[data-files]", form);
    const fileList = $("[data-file-list]", form);
    const done = $("[data-done]", box);
    const t0 = Date.now();
    let cur = 1;
    let files = [];
    let busy = false;

    const svc = () => byId[$('[name="service"]:checked', form)?.value];

    const estimate = () => {
      const s = svc();
      const sum = $("[data-sum]", form);
      const note = $("[data-sum-note]", form);
      if (!s) return "";
      if (s.price) {
        const n = Math.max(1, Math.min(20, parseInt(qty.value, 10) || 1));
        sum.textContent = "от " + money(s.price * n);
        note.textContent = `${n} ${plural(n, s.unit)} × от ${money(s.price)}. Простой монтаж без лесов, точная цена после осмотра.`;
      } else {
        sum.textContent = s.id === "consult" ? "Подскажем по фото" : "По расчёту";
        note.textContent = "Назовём ориентир по фото, точную стоимость — после осмотра.";
      }
      return sum.textContent;
    };

    const setupStep2 = () => {
      const s = svc();
      if (!s) return;
      $("[data-q2]", form).textContent = s.price ? s.name : (s.id === "consult" ? "Расскажите, что беспокоит" : s.name);
      $("[data-qty-wrap]", form).hidden = !s.price;
      if (s.price) $("[data-qty-label]", form).textContent = `Сколько ${s.unit[2]}`;
      $$("[data-detail]", form).forEach((g) => { g.hidden = g.dataset.detail !== s.detail; });
      estimate();
    };

    const show = (n, focus = true, track = true) => {
      cur = n;
      steps.forEach((st) => { const on = Number(st.dataset.step) === n; st.hidden = !on; st.classList.toggle("is-on", on); });
      prog.forEach((li, i) => li.classList.toggle("is-on", i < n));
      btnBack.hidden = n === 1;
      btnNext.hidden = n === 3;
      btnSubmit.hidden = n !== 3;
      status.hidden = true;
      if (n === 2) setupStep2();
      if (focus) {
        const legend = $(`[data-step="${n}"] .calc__q`, form);
        legend?.setAttribute("tabindex", "-1");
        legend?.focus({ preventScroll: true });
        const top = box.getBoundingClientRect().top;
        if (top < 60 || top > innerHeight * 0.5) box.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
      }
      if (track) goal("calc_step", { step: n });
    };

    const err = (key, on, text) => { const el = $(`[data-err="${key}"]`, form); if (!el) return; if (text) el.textContent = text; el.hidden = !on; };

    const validate = (n) => {
      if (n === 1) { const ok = !!svc(); err("service", !ok); return ok; }
      if (n === 3) {
        const p = normPhone(phone.value);
        const okPhone = p.length === 10 && /^[3-9]/.test(p);
        phone.classList.toggle("is-bad", !okPhone);
        phone.closest(".fld").querySelector(".fld__err").hidden = okPhone;
        const consent = $('[name="consent"]', form).checked;
        err("consent", !consent);
        if (!okPhone) { phone.focus(); return false; }
        return consent;
      }
      return true;
    };

    // Шаг 1: выбор услуги кликом сразу ведёт дальше; стрелками на клавиатуре — нет.
    $$('[name="service"]', form).forEach((r) => {
      r.addEventListener("change", () => { err("service", false); goalOnce("calc_service", { service: r.value }); });
      r.closest("label").addEventListener("click", (e) => { if (e.detail > 0) setTimeout(() => { if (svc()) show(2); }, 180); });
    });
    btnNext.addEventListener("click", () => { if (validate(cur)) show(cur + 1); });
    btnBack.addEventListener("click", () => show(cur - 1));

    $$("[data-qty]", form).forEach((b) => b.addEventListener("click", () => {
      qty.value = Math.max(1, Math.min(20, (parseInt(qty.value, 10) || 1) + Number(b.dataset.qty)));
      estimate();
    }));
    qty.addEventListener("input", estimate);

    // Enter на первых шагах не отправляет форму, а ведёт дальше.
    form.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.target.tagName !== "TEXTAREA" && e.target.type !== "submit" && e.target.tagName !== "BUTTON") {
        e.preventDefault();
        if (cur < 3) { if (validate(cur)) show(cur + 1); }
      }
    });

    // Телефон: маска и цель «начал заполнять контакты».
    phone.addEventListener("input", () => {
      const pos = phone.value.length;
      phone.value = digits(phone.value) ? fmtPhone(phone.value) : "";
      if (document.activeElement === phone && pos >= phone.value.length - 1) phone.setSelectionRange(phone.value.length, phone.value.length);
      phone.classList.remove("is-bad");
    });
    phone.addEventListener("focus", () => { if (!phone.value) phone.value = "+7 ("; });
    phone.addEventListener("blur", () => { if (digits(phone.value).length <= 1) phone.value = ""; });
    $$('[data-step="3"] input, [data-step="3"] textarea', form).forEach((i) => i.addEventListener("focus", () => goalOnce("form_start"), { once: true }));
    $('[name="consent"]', form).addEventListener("change", () => err("consent", false));

    // Фото
    const renderFiles = () => {
      fileList.innerHTML = "";
      files.forEach((f, idx) => {
        const li = document.createElement("li");
        li.className = "thumb";
        const img = document.createElement("img");
        img.alt = f.name;
        img.src = URL.createObjectURL(f);
        img.onload = () => URL.revokeObjectURL(img.src);
        const del = document.createElement("button");
        del.type = "button";
        del.setAttribute("aria-label", "Убрать фото " + f.name);
        del.innerHTML = '<svg aria-hidden="true"><use href="#i-close"/></svg>';
        del.addEventListener("click", () => { files.splice(idx, 1); renderFiles(); });
        li.append(img, del);
        fileList.appendChild(li);
      });
    };
    fileInput.addEventListener("change", async () => {
      const picked = Array.from(fileInput.files || []);
      fileInput.value = "";
      const bad = picked.filter((f) => !/^image\//.test(f.type));
      const good = picked.filter((f) => /^image\//.test(f.type));
      let msg = bad.length ? "Можно прикрепить только фотографии." : "";
      for (const f of good) {
        if (files.length >= 5) { msg = "Не больше 5 фото."; break; }
        const s = await shrink(f);
        if (s.size > 10 * 1024 * 1024) { msg = "Фото больше 10 МБ не прикрепить, пришлите его в MAX."; continue; }
        files.push(s);
      }
      err("files", !!msg, msg);
      renderFiles();
      if (files.length) goalOnce("photo_added", { count: files.length });
    });

    const leadText = (fd) => {
      const s = svc();
      return [
        "Заявка с сайта векторклимата.рф",
        s ? `Работа: ${s.name}` : "",
        s && s.price ? `Количество: ${fd.get("qty")}` : "",
        fd.get("roof") ? `Кровля: ${fd.get("roof")}` : "",
        fd.get("wall") ? `Стена: ${fd.get("wall")}` : "",
        fd.get("comment") ? `Задача: ${fd.get("comment")}` : "",
        `Ориентир: ${estimate()}`,
        fd.get("name") ? `Имя: ${fd.get("name")}` : "",
        `Телефон: ${fd.get("phone")}`,
      ].filter(Boolean).join("\n");
    };

    const okTitle = $("[data-done-title]", done).textContent;
    const okText = $("[data-done-text]", done).textContent;
    const finish = (ok, text) => {
      form.hidden = true;
      done.hidden = false;
      done.classList.toggle("is-warn", !ok);
      if (!ok) {
        $("[data-done-title]", done).textContent = "Заявка не отправилась";
        $("[data-done-text]", done).textContent = "Похоже, сбой связи. Чтобы заявка не потерялась, позвоните или отправьте её в MAX" + (text ? " — текст уже скопирован, просто вставьте его в чат." : ".");
        const a = document.createElement("a");
        a.className = "btn btn--accent";
        a.href = cfg.max || "#";
        a.target = "_blank";
        a.rel = "noopener";
        a.textContent = "Отправить в MAX";
        a.addEventListener("click", () => goal("max_click"));
        $("[data-done-actions]", done).prepend(a);
        $(".calc__done-ic use", done).setAttribute("href", "#i-alert");
        const retry = document.createElement("button");
        retry.type = "button";
        retry.className = "btn btn--ghost";
        retry.textContent = "Попробовать ещё раз";
        retry.addEventListener("click", () => {
          a.remove(); retry.remove();
          $(".calc__done-ic use", done).setAttribute("href", "#i-check");
          done.classList.remove("is-warn");
          $("[data-done-title]", done).textContent = okTitle;
          $("[data-done-text]", done).textContent = okText;
          done.hidden = true; form.hidden = false;
        });
        $("[data-done-actions]", done).append(retry);
      }
      done.focus({ preventScroll: true });
      done.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "center" });
    };

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (busy || cur !== 3) return;
      if (!validate(3)) return;
      busy = true;
      btnSubmit.disabled = true;
      const label = btnSubmit.textContent;
      btnSubmit.textContent = "Отправляем…";

      const fd = new FormData();
      const src = new FormData(form);
      const s = svc();
      fd.set("service", s ? s.id : "");
      fd.set("service_name", s ? s.name : "");
      if (s && s.price) fd.set("qty", src.get("qty") || "1");
      ["roof", "wall", "comment", "name", "website"].forEach((k) => { const v = src.get(k); if (v) fd.set(k, String(v).slice(0, 1000)); });
      fd.set("phone", "+7" + normPhone(src.get("phone")));
      fd.set("estimate", estimate());
      fd.set("page", location.pathname);
      fd.set("ref", document.referrer.slice(0, 300));
      const q = new URLSearchParams(location.search);
      ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "yclid"].forEach((k) => { if (q.get(k)) fd.set(k, q.get(k).slice(0, 200)); });
      fd.set("t", String(Math.round((Date.now() - t0) / 1000)));
      files.forEach((f) => fd.append("photos", f, f.name));
      const text = leadText(src);

      let ok = false;
      try {
        if (!cfg.leadEndpoint) throw new Error("no endpoint");
        const ctl = new AbortController();
        const timer = setTimeout(() => ctl.abort(), 30000);
        const res = await fetch(cfg.leadEndpoint, { method: "POST", body: fd, signal: ctl.signal, headers: { Accept: "application/json" } });
        clearTimeout(timer);
        const j = await res.json().catch(() => ({}));
        ok = res.ok && j.ok === true;
      } catch (_) { ok = false; }

      if (ok) {
        goal("lead_sent", { service: s ? s.id : "", photos: files.length });
        finish(true);
      } else {
        goal("lead_error");
        let copied = false;
        try { await navigator.clipboard.writeText(text); copied = true; } catch (_) {}
        finish(false, copied);
      }
      busy = false;
      btnSubmit.disabled = false;
      btnSubmit.textContent = label;
    });

    // Ссылки «Рассчитать» в карточках выбирают услугу заранее.
    $$("[data-calc-pick]").forEach((a) => a.addEventListener("click", (e) => {
      const r = $(`[name="service"][value="${a.dataset.calcPick}"]`, form);
      if (!r) return;
      e.preventDefault();
      r.checked = true;
      goalOnce("calc_service", { service: r.value });
      show(2, false);
      box.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
    }));

    // На странице услуги она уже выбрана — начинаем со второго шага.
    if (svc()) show(2, false, false); else show(1, false, false);
  }

  applyContacts();
  initChrome();
  initMenu();
  initReviews();
  initLightbox();
  initReveal();
  initCalc();
})();
