# Installing ocioso-pi

[🇧🇷 Português](INSTALACAO.md) · 🇺🇸 English

## Before you start

- **Board:** Raspberry Pi (or another Linux with systemd) with Python 3. Raspberry Pi OS already has everything.
- **A user with sudo.** The default Raspberry Pi OS user has it.
- **A keyboard, mouse or scanner attached.** Without any of them, the board reboots every interval.
- **Know what it does:** the board will **reboot by itself** after the configured idle time. SSH sessions do not count as activity.

Type all commands below in the board's **Terminal** (menu › Accessories › Terminal) or over SSH.

## Option A: online (git)

```bash
git clone https://github.com/AlexanderLemos/ocioso-pi.git
cd ocioso-pi
sudo bash install.sh
```

The installer lists what it will do and asks `Continuar? [s/N]` ("Continue? [y/N]"). Type `s` and press Enter.

For a different time, e.g. 60 minutes: `sudo bash install.sh --minutos 60`.

## Option B: online, without git

```bash
wget https://github.com/AlexanderLemos/ocioso-pi/archive/refs/heads/main.zip -O ocioso-pi.zip
unzip ocioso-pi.zip
cd ocioso-pi-main
sudo bash install.sh
```

## Option C: offline (USB stick)

1. On a computer with internet, download the .zip: on the repository page, **Code › Download ZIP**.
2. Copy the .zip to a USB stick and plug it into the board.
3. On the board, copy and unzip it **into your home folder**. FAT/exFAT sticks do not keep Linux permissions, so do not install directly from the stick:
   ```bash
   ls /media/$USER/                      # shows the stick name, e.g. MYSTICK
   cp /media/$USER/MYSTICK/ocioso-pi-main.zip ~/
   cd ~ && unzip ocioso-pi-main.zip && cd ocioso-pi-main
   sudo bash install.sh
   ```

ocioso-pi does not need to download anything.

## Check that it works

```bash
systemctl is-active ocioso-pi        # should print: active
journalctl -u ocioso-pi -n 20        # should show "ocioso-pi 1.0.0 iniciado" and "monitorando /dev/input/...: <keyboard name>"
```

If your keyboard, mouse or scanner is **not** in the "monitorando" list, it will not count as activity. See [Troubleshooting](#troubleshooting).

## Test without waiting 40 minutes

This test does not reboot the board:

```bash
sudo IDLE_MINUTES=0.5 DRY_RUN=1 python3 /usr/local/bin/ocioso-pi.py
```

1. Don't touch anything for 30 s. You should see `0.5 min sem atividade -> reiniciando` ("no activity -> rebooting").
2. Move the mouse and the countdown starts over.
3. Exit with `Ctrl+C`.

## What the installer changes

| File | What |
|---|---|
| `/usr/local/bin/ocioso-pi.py` | the program |
| `/etc/systemd/system/ocioso-pi.service` | the service, enabled at boot |
| `/etc/default/ocioso-pi` | the configuration. **Created only the first time**: updates keep yours. |

Nothing else is changed.

## Update

```bash
cd ocioso-pi && git pull && sudo bash install.sh
```

Without git, download the .zip again (option B or C) and run `install.sh`. Your configuration is kept.

## Uninstall

```bash
sudo bash uninstall.sh          # removes program and service; keeps /etc/default/ocioso-pi
sudo bash uninstall.sh --tudo   # also removes the configuration
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ERRO: rode com sudo` ("run with sudo") | Use `sudo bash install.sh` (with `bash`). |
| `Permission denied` when running from the USB stick | Copy to your home folder first (option C, step 3). |
| It reboots while people are using it | `journalctl -u ocioso-pi -n 50`: is the device listed under "monitorando"? If not, it may be excluded (`EXCLUDE_DEVICES`) or plugged into a faulty hub. |
| It **never** reboots | A device may be sending events by itself (stuck key, faulty scanner). Unplug one at a time and watch the log. |
| I want a different time | `sudo nano /etc/default/ocioso-pi`, change `IDLE_MINUTES`, then `sudo systemctl restart ocioso-pi`. |
| `AVISO: IDLE_MINUTES=... menor que o minimo` | Outside test mode the minimum is 5 minutes. Use `DRY_RUN=1` to test with less. |
