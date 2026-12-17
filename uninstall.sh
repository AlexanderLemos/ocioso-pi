#!/bin/bash
# Remove o ocioso-pi. A configuracao /etc/default/ocioso-pi e mantida (use --tudo para apagar).
set -euo pipefail
TUDO=0; [ "${1:-}" = "--tudo" ] && TUDO=1
[ "$(id -u)" -eq 0 ] || { echo "ERRO: rode com sudo:  sudo bash $0"; exit 1; }
systemctl disable --now ocioso-pi.service 2>/dev/null || true
rm -f /etc/systemd/system/ocioso-pi.service /usr/local/bin/ocioso-pi.py
systemctl daemon-reload
if [ "$TUDO" = 1 ]; then
    rm -f /etc/default/ocioso-pi
    echo "ocioso-pi removido, inclusive a configuracao."
else
    echo "ocioso-pi removido. Configuracao mantida em /etc/default/ocioso-pi (apague com --tudo)."
fi
