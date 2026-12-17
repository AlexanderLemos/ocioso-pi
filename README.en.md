# ocioso-pi ⏳

[🇧🇷 Português](README.md) · 🇺🇸 English

*"Ocioso" is Portuguese for "idle".* Reboots the Raspberry Pi when it sits **idle**: after **40 minutes** (configurable) **with nobody using the keyboard, mouse or barcode scanner**.

Useful for kiosks, TV dashboards and shop-floor terminals that should return to a clean state on their own when left idle (frozen browser, forgotten session, accumulated memory).

- Runs as a **systemd service** from boot, with no screen or logged-in user needed.
- **No dependencies:** just Python 3, already included in Raspberry Pi OS.
- **Clean** reboot (`systemctl reboot`): other services shut down properly.
- Works together with [sentinela-pi](https://github.com/AlexanderLemos/sentinela-pi), which logs each reboot as caused by ocioso-pi.

> Messages, logs and configuration comments are in Portuguese.

## Quick install

```bash
git clone https://github.com/AlexanderLemos/ocioso-pi.git
cd ocioso-pi
sudo bash install.sh
```

The installer **lists everything it will change and asks for confirmation** first. To only preview, changing nothing: `bash install.sh --simular`.

➡️ Full step-by-step guide, offline install and troubleshooting: **[INSTALL.md](INSTALL.md)**

## Configuration

File `/etc/default/ocioso-pi`. After editing: `sudo systemctl restart ocioso-pi`.

| Option | Default | What it does |
|---|---|---|
| `IDLE_MINUTES` | `40` | Idle minutes before rebooting. **Minimum 5**, so the board can't fall into a reboot loop. |
| `EXCLUDE_DEVICES` | `vc4-hdmi` | Comma-separated device-name fragments to ignore. |
| `DRY_RUN` | `0` | `1` = only logs and never reboots (test). Any value is allowed in this mode, e.g. `0.5`. |

## Useful commands

| To... | Command |
|---|---|
| Follow the log | `journalctl -u ocioso-pi -f` |
| Check it is running | `systemctl status ocioso-pi` |
| Test without rebooting (30 s) | `sudo IDLE_MINUTES=0.5 DRY_RUN=1 python3 /usr/local/bin/ocioso-pi.py` |
| Pause until next boot | `sudo systemctl stop ocioso-pi` |
| Turn off for good | `sudo systemctl disable --now ocioso-pi` |

## How it works

1. Opens the kernel input devices (`/dev/input/event*`), except the excluded ones.
2. Counts as activity: key press, click and barcode scan (`EV_KEY`), mouse movement (`EV_REL`) and touch (`EV_ABS`).
3. Looks for newly plugged devices every 10 s.
4. Uses a monotonic clock, so it is not affected by time changes.
5. When the limit is reached, it logs `X min sem atividade -> reiniciando` and reboots. If the reboot does not happen, it retries every 60 s.

**Not counted as activity:** SSH sessions, running programs, network, printing or Docker.

## Privacy and security

- ocioso-pi **never stores or logs what was typed or scanned**. It only checks *whether* an event happened and discards the content immediately. See [`has_activity()`](ocioso-pi.py).
- It runs as root because it needs to read `/dev/input` and request the reboot. The service is **sandboxed by systemd**:
  - no network (`PrivateNetwork`);
  - read-only filesystem (`ProtectSystem=strict`);
  - no access to `/home`;
  - **read-only** access to input devices only (`DeviceAllow=char-input r`).
- To report a vulnerability, see [SECURITY.md](SECURITY.md).

## Caveats

- During a long run with nobody touching the board, it reboots every `IDLE_MINUTES`.
- There is no on-screen warning before rebooting: unsaved work is lost.
- A device that "talks by itself" (stuck key, faulty scanner) prevents the reboot.
- With no keyboard, mouse or scanner attached, the board reboots every `IDLE_MINUTES`.

## License

[MIT](LICENSE) © 2026 AlexanderLemos
