#!/bin/bash
# Выкладка сайта и сервиса заявок: bash _server/deploy.sh   (из корня проекта)
set -euo pipefail
cd "$(dirname "$0")/.."
python3 _build/build.py
rsync -az --delete \
  --exclude .git --exclude .claude --exclude _source --exclude _build --exclude _server \
  --exclude README.md --exclude .gitignore --exclude '2026-11-23 *.jpg' --exclude '2026-11-30 *.jpg' \
  --exclude '/*.png' --exclude '*.textClipping' --exclude .DS_Store \
  --exclude '/*.jpg' --exclude /direct-foto --exclude /.playwright-mcp \
  ./ vektor:/var/www/vektorklimata/
ssh vektor 'mkdir -p /opt/vektor-leads'
scp -q _server/lead_server.py _server/configure.sh vektor:/opt/vektor-leads/
scp -q _server/vektor-leads.service vektor:/etc/systemd/system/
scp -q _server/nginx-lead.conf vektor:/tmp/nginx-lead.conf
ssh vektor 'set -e
  touch /etc/vektor-leads.env; chmod 600 /etc/vektor-leads.env
  systemctl daemon-reload; systemctl enable --now vektor-leads; systemctl restart vektor-leads
  CONF=$(grep -l "vektorklimata" /etc/nginx/sites-enabled/* | head -1)
  if ! grep -q "location ^~ /api/lead" "$CONF"; then
    cp "$CONF" /root/nginx-site.bak
    python3 - "$CONF" <<PY
import sys; p=sys.argv[1]; s=open(p).read(); blk=open("/tmp/nginx-lead.conf").read()
s=s.replace("    location / {", blk+"\n    location / {", 1); open(p,"w").write(s)
PY
  fi
  # Своя страница 404 вместо стандартной nginx
  if ! grep -q "error_page 404" "$CONF"; then
    cp "$CONF" /root/nginx-site.bak404
    sed -i "0,/    charset utf-8;/s//    charset utf-8;\n    error_page 404 \/404.html;/" "$CONF"
  fi
  nginx -t && systemctl reload nginx
  sleep 1; curl -s https://xn--80aaemplaikqwwh.xn--p1ai/api/lead/health || true; echo
  systemctl is-active vektor-leads'
# Сообщаем Яндексу и Bing о страницах (IndexNow): ключ — файл <ключ>.txt в корне сайта
KEY=$(ls | grep -E '^[0-9a-f]{32}\.txt$' | head -1 | sed 's/\.txt$//')
if [ -n "$KEY" ]; then
  URLS=$(python3 -c "import re;print(','.join('\"'+u+'\"' for u in re.findall(r'<loc>([^<]+)</loc>',open('sitemap.xml').read())))")
  for EP in https://yandex.com/indexnow https://www.bing.com/indexnow; do
    curl -s -o /dev/null -w "IndexNow $EP: %{http_code}\n" -X POST "$EP" -H 'Content-Type: application/json; charset=utf-8' \
      -d "{\"host\":\"xn--80aaemplaikqwwh.xn--p1ai\",\"key\":\"$KEY\",\"keyLocation\":\"https://xn--80aaemplaikqwwh.xn--p1ai/$KEY.txt\",\"urlList\":[$URLS]}"
  done
fi
echo "Готово. Каналы доставки: ssh -t vektor bash /opt/vektor-leads/configure.sh"
