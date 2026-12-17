#!/usr/bin/env python3
"""ocioso-pi: reinicia o Raspberry Pi depois de N minutos sem uso de teclado, mouse ou leitor de
codigo de barras.

Le os eventos do kernel (/dev/input/event*) so para saber SE houve atividade: o conteudo (quais
teclas, o que foi lido) nao e guardado nem registrado em lugar nenhum.

Sem dependencias externas. Configuracao: /etc/default/ocioso-pi
  IDLE_MINUTES     minutos sem atividade antes de reiniciar (padrao 40; minimo 5 fora do teste)
  EXCLUDE_DEVICES  trechos de nome de dispositivos a ignorar, separados por virgula (padrao vc4-hdmi)
  DRY_RUN          1 = so registra no log, nao reinicia (teste)
"""
import glob
import os
import select
import struct
import subprocess
import sys
import time

VERSION = '1.0.0'
MIN_MINUTES = 5          # protecao: abaixo disso a placa poderia entrar em ciclo de reinicios
RESCAN_EVERY = 10        # segundos: detecta dispositivos conectados depois (hotplug)
EVENT_FMT = 'llHHi'      # struct input_event (timeval, type, code, value)
EVENT_SIZE = struct.calcsize(EVENT_FMT)
EV_KEY, EV_REL, EV_ABS = 0x01, 0x02, 0x03
ACTIVITY_TYPES = {EV_KEY, EV_REL, EV_ABS}  # tecla/leitura, movimento, toque


def log(msg):
    print(msg, flush=True)


def load_config(environ=os.environ):
    """Le e valida a configuracao. Devolve (segundos, lista de exclusao, dry_run, avisos)."""
    warnings = []
    dry_run = environ.get('DRY_RUN', '0').strip() == '1'
    raw = environ.get('IDLE_MINUTES', '40').strip() or '40'
    try:
        minutes = float(raw)
    except ValueError:
        warnings.append(f'IDLE_MINUTES={raw!r} invalido; usando 40')
        minutes = 40.0
    if minutes <= 0:
        warnings.append(f'IDLE_MINUTES={raw!r} invalido; usando 40')
        minutes = 40.0
    if minutes < MIN_MINUTES and not dry_run:
        warnings.append(f'IDLE_MINUTES={minutes:g} e menor que o minimo de {MIN_MINUTES} min fora do teste '
                        f'(DRY_RUN=1); usando {MIN_MINUTES}')
        minutes = MIN_MINUTES
    exclude = [s.strip().lower() for s in environ.get('EXCLUDE_DEVICES', 'vc4-hdmi').split(',') if s.strip()]
    return minutes * 60, exclude, dry_run, warnings


def is_excluded(name, exclude):
    return any(x in name.lower() for x in exclude)


def has_activity(data):
    """True se o bloco lido de /dev/input tem algum evento de tecla, movimento ou toque."""
    for i in range(0, len(data) - EVENT_SIZE + 1, EVENT_SIZE):
        _, _, etype, _, _ = struct.unpack_from(EVENT_FMT, data, i)
        if etype in ACTIVITY_TYPES:
            return True
    return False


def device_name(path):
    try:
        with open(f'/sys/class/input/{os.path.basename(path)}/device/name') as f:
            return f.read().strip()
    except OSError:
        return '?'


def main():
    idle_seconds, exclude, dry_run, warnings = load_config()
    for w in warnings:
        log(f'AVISO: {w}')
    devices = {}  # fd -> (path, name)
    last_activity = time.monotonic()
    last_scan = 0.0

    def scan():
        open_paths = {p for p, _ in devices.values()}
        for path in sorted(glob.glob('/dev/input/event*')):
            if path in open_paths:
                continue
            name = device_name(path)
            if is_excluded(name, exclude):
                continue
            try:
                fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
            except OSError as e:
                log(f'nao foi possivel abrir {path} ({name}): {e}')
                continue
            devices[fd] = (path, name)
            log(f'monitorando {path}: {name}')

    log(f'ocioso-pi {VERSION} iniciado: reinicia apos {idle_seconds / 60:g} min sem atividade'
        + (' [DRY_RUN: so registra, nao reinicia]' if dry_run else ''))

    while True:
        now = time.monotonic()
        if now - last_scan >= RESCAN_EVERY:
            scan()
            last_scan = now

        idle = now - last_activity
        if idle >= idle_seconds:
            log(f'{idle / 60:.1f} min sem atividade -> reiniciando')
            if dry_run:
                last_activity = time.monotonic()
                continue
            subprocess.run(['systemctl', 'reboot'], check=False)
            time.sleep(60)  # se o reinicio nao acontecer, tenta de novo
            continue

        timeout = min(RESCAN_EVERY, idle_seconds - idle)
        try:
            ready, _, _ = select.select(list(devices), [], [], timeout)
        except InterruptedError:
            continue

        for fd in ready:
            try:
                data = os.read(fd, EVENT_SIZE * 64)
            except BlockingIOError:
                continue
            except OSError:
                data = b''
            if not data:  # dispositivo removido
                path, name = devices.pop(fd)
                os.close(fd)
                log(f'dispositivo removido: {path} ({name})')
                continue
            if has_activity(data):
                last_activity = time.monotonic()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
