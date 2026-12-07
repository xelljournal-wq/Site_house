#!/bin/bash
# Запускать на сервере: bash /opt/vektor-leads/configure.sh
# Спрашивает доступы к каналам доставки (ввод скрыт), пишет /etc/vektor-leads.env, проверяет доставку.
set -e
ENV=/etc/vektor-leads.env
touch "$ENV"; chmod 600 "$ENV"
set_kv() { grep -v "^$1=" "$ENV" > "$ENV.tmp" || true; [ -n "$2" ] && echo "$1=$2" >> "$ENV.tmp"; mv "$ENV.tmp" "$ENV"; chmod 600 "$ENV"; }

echo "== Канал 1: бот MAX (сообщение с фото приходит в MAX). Enter — пропустить."
read -rsp "Токен бота MAX: " T; echo
if [ -n "$T" ]; then
  set_kv MAX_TOKEN "$T"
  echo "Напишите своему боту в MAX любое сообщение (например «привет»), потом нажмите Enter."
  read -r _
  LEADS_ENV=$ENV python3 /opt/vektor-leads/lead_server.py max-whoami
  read -rp "Вставьте число MAX_USER_ID из строки выше: " U
  set_kv MAX_USER_ID "$U"
fi

echo "== Канал 2: почта Яндекса (письмо с фото). Enter — пропустить."
read -rp "Ящик Яндекса (отправитель), например name@yandex.ru: " M
if [ -n "$M" ]; then
  read -rsp "Пароль приложения Яндекса (id.yandex.ru → Безопасность → Пароли приложений → Почта): " P; echo
  read -rp "Куда слать заявки [$M]: " TO
  set_kv SMTP_USER "$M"; set_kv SMTP_PASS "$P"; set_kv MAIL_TO "${TO:-$M}"
fi

systemctl restart vektor-leads
echo "== Тест доставки:"
LEADS_ENV=$ENV python3 /opt/vektor-leads/lead_server.py test
