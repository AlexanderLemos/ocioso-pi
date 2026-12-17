#!/bin/bash
# Instala ou atualiza o ocioso-pi.
# Uso: sudo bash install.sh [--minutos N] [--sim] [--simular] [--ajuda]
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
MINUTOS=""; SIM=0; SIMULAR=0

ajuda() {
    cat <<'TXT'
Instala o ocioso-pi: reinicia a placa depois de N minutos sem uso de teclado, mouse ou leitor.

  sudo bash install.sh                 instala (mostra o que vai fazer e pede confirmacao)
  sudo bash install.sh --minutos 60    define o tempo na PRIMEIRA instalacao (padrao 40, minimo 5)
  sudo bash install.sh --sim           nao pergunta (para scripts)
  bash install.sh --simular            so mostra o que faria, sem mudar nada (nao precisa de sudo)
TXT
}

while [ $# -gt 0 ]; do
    case "$1" in
        --minutos) MINUTOS="${2:-}"; shift 2 ;;
        --sim|-y) SIM=1; shift ;;
        --simular) SIMULAR=1; shift ;;
        --ajuda|-h|--help) ajuda; exit 0 ;;
        *) echo "Opcao desconhecida: $1"; echo; ajuda; exit 1 ;;
    esac
done

if [ -n "$MINUTOS" ] && ! [[ "$MINUTOS" =~ ^[0-9]+$ && "$MINUTOS" -ge 5 && "$MINUTOS" -le 1440 ]]; then
    echo "ERRO: --minutos precisa ser um numero inteiro entre 5 e 1440."; exit 1
fi
for f in ocioso-pi.py ocioso-pi.service ocioso-pi.conf; do
    [ -f "$DIR/$f" ] || { echo "ERRO: arquivo $f nao encontrado em $DIR."; exit 1; }
done
command -v python3 >/dev/null || { echo "ERRO: python3 nao encontrado."; exit 1; }
command -v systemctl >/dev/null || { echo "ERRO: este sistema nao usa systemd."; exit 1; }

CONF_EXISTE=0; [ -f /etc/default/ocioso-pi ] && CONF_EXISTE=1
echo "O instalador vai:"
echo "  1. copiar o programa para       /usr/local/bin/ocioso-pi.py"
echo "  2. copiar o servico para        /etc/systemd/system/ocioso-pi.service"
if [ "$CONF_EXISTE" = 1 ]; then
    echo "  3. MANTER a configuracao atual  /etc/default/ocioso-pi"
else
    echo "  3. criar a configuracao         /etc/default/ocioso-pi  (IDLE_MINUTES=${MINUTOS:-40})"
fi
echo "  4. ativar e iniciar o servico ocioso-pi (inicia sozinho a cada boot)"
echo
echo "ATENCAO: depois disso a placa REINICIA SOZINHA quando ficar ${MINUTOS:-40} min sem uso de"
echo "teclado, mouse ou leitor. Acesso por SSH NAO conta como uso. Trabalho nao salvo e perdido."
echo

if [ "$SIMULAR" = 1 ]; then echo "(--simular: nada foi alterado)"; exit 0; fi
[ "$(id -u)" -eq 0 ] || { echo "ERRO: rode com sudo:  sudo bash $0"; exit 1; }
if [ "$SIM" = 0 ]; then
    read -r -p "Continuar? [s/N] " resp
    case "$resp" in s|S|sim|SIM) ;; *) echo "Cancelado. Nada foi alterado."; exit 0 ;; esac
fi

install -m 755 "$DIR/ocioso-pi.py" /usr/local/bin/ocioso-pi.py
install -m 644 "$DIR/ocioso-pi.service" /etc/systemd/system/ocioso-pi.service
if [ "$CONF_EXISTE" = 0 ]; then
    install -m 644 "$DIR/ocioso-pi.conf" /etc/default/ocioso-pi
    [ -n "$MINUTOS" ] && sed -i "s/^IDLE_MINUTES=.*/IDLE_MINUTES=$MINUTOS/" /etc/default/ocioso-pi
fi
systemctl daemon-reload
systemctl enable ocioso-pi.service
systemctl restart ocioso-pi.service
sleep 2
echo
systemctl --no-pager status ocioso-pi.service | head -12 || true
echo
if systemctl is-active --quiet ocioso-pi.service; then
    echo "OK: ocioso-pi instalado e ATIVO."
else
    echo "ATENCAO: o servico nao esta ativo. Veja: journalctl -u ocioso-pi -n 30"
    exit 1
fi
echo "Ver o log ao vivo:  journalctl -u ocioso-pi -f"
echo "Mudar o tempo:      sudo nano /etc/default/ocioso-pi  e depois  sudo systemctl restart ocioso-pi"
