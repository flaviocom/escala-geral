#!/bin/sh
# Implantação do servidor do escala-geral na VPS (SOL-20261229-83). Roda NA VPS, como root:
#   sh /opt/escala-geral/app/servidor/implantar.sh <sha>
# Serviço, porta, dados, configuração e agendador PRÓPRIOS — nada da escala dos porteiros
# (/root/escala_lembrete, escala-admin) é lido para escrita ou reiniciado aqui.
set -eu
SHA="${1:?informe o commit}"
BASE=/opt/escala-geral
APP=$BASE/app
mkdir -p "$BASE/dados"
chmod 700 "$BASE" "$BASE/dados"
if [ ! -d "$APP/.git" ]; then
  git clone -q https://github.com/flaviocom/escala-geral.git "$APP"
fi
git -C "$APP" fetch -q origin
git -C "$APP" checkout -q --detach "$SHA"
test -f "$APP/servidor/.env" || { echo "falta $APP/servidor/.env (copie de servidor/env.exemplo)"; exit 1; }
chmod 600 "$APP/servidor/.env"
sed -i "s/^ESCALA_GERAL_SHA=.*/ESCALA_GERAL_SHA=$SHA/" "$APP/servidor/.env"
grep -q '^ESCALA_GERAL_SHA=' "$APP/servidor/.env" || echo "ESCALA_GERAL_SHA=$SHA" >> "$APP/servidor/.env"
# DEC-20261231-08 (SOL-20261231-64): a lista de destinos, o redirecionamento ao dono e a lista de contas
# não existem mais no código; tirá-los do .env evita que alguém pense que ainda protegem algo.
sed -i '/^ESCALA_GERAL_DESTINOS_PERMITIDOS=/d; /^ESCALA_GERAL_REDIRECIONAR=/d; /^ESCALA_GERAL_CONTAS_LIBERADAS=/d' "$APP/servidor/.env"
# O agendador do cron não herda o ambiente da unidade systemd: sem estas linhas ele lia a pasta
# servidor/dados (vazia) e nunca via as organizações (achado de 31/12/2026).
grep -q '^ESCALA_GERAL_DADOS=' "$APP/servidor/.env" || echo "ESCALA_GERAL_DADOS=$BASE/dados" >> "$APP/servidor/.env"
grep -q '^ESCALA_GERAL_ORIGEM=' "$APP/servidor/.env" || echo "ESCALA_GERAL_ORIGEM=https://escalas.charmway.com.br" >> "$APP/servidor/.env"
# O Traefik (rede docker_gwbridge) precisa alcançar a porta na ponte; mesma forma da regra do escala-admin.
ufw status | grep -q '18790/tcp on docker_gwbridge' || \
  ufw allow in on docker_gwbridge from 172.19.0.0/16 to 172.19.0.1 port 18790 proto tcp comment "escala-geral via traefik" >/dev/null
cp "$APP/servidor/escala-geral.service" /etc/systemd/system/escala-geral.service
cp "$APP/servidor/traefik-escala-geral.yml" /opt/traefik/dynamic/escala-geral.yml
LINHA='*/2 * * * * cd /opt/escala-geral/app && umask 077 && ESCALA_GERAL_DADOS=/opt/escala-geral/dados /usr/bin/python3 -B servidor/escala_geral.py --agendador >> /opt/escala-geral/agendador.log 2>&1'
( crontab -l 2>/dev/null | grep -v 'escala-geral/app' ; echo "$LINHA" ) | crontab -
systemctl daemon-reload
systemctl enable -q escala-geral
systemctl restart escala-geral
sleep 2
systemctl is-active escala-geral
