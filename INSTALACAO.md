# Instalação do ocioso-pi

🇧🇷 Português · [🇺🇸 English](INSTALL.md)

## Antes de começar

- **Placa:** Raspberry Pi (ou outro Linux com systemd) com Python 3. No Raspberry Pi OS já vem tudo.
- **Usuário com sudo.** O usuário padrão do Raspberry Pi OS tem.
- **Teclado, mouse ou leitor conectado.** Sem nenhum deles, a placa reinicia a cada intervalo.
- **Saiba o que ele faz:** a placa vai **reiniciar sozinha** quando ficar o tempo configurado sem uso. Acesso por SSH não conta como uso.

Todos os comandos abaixo são digitados no **Terminal** da placa (menu › Acessórios › Terminal) ou por SSH.

## Opção A: com internet (git)

```bash
git clone https://github.com/AlexanderLemos/ocioso-pi.git
cd ocioso-pi
sudo bash install.sh
```

O instalador mostra a lista do que vai fazer e pergunta `Continuar? [s/N]`. Digite `s` e Enter.

Para usar outro tempo, por exemplo 60 minutos: `sudo bash install.sh --minutos 60`.

## Opção B: com internet, sem git

```bash
wget https://github.com/AlexanderLemos/ocioso-pi/archive/refs/heads/main.zip -O ocioso-pi.zip
unzip ocioso-pi.zip
cd ocioso-pi-main
sudo bash install.sh
```

## Opção C: sem internet (pendrive)

1. Num computador com internet, baixe o .zip: na página do repositório, botão **Code › Download ZIP**.
2. Copie o .zip para o pendrive e conecte o pendrive na placa.
3. Na placa, copie e descompacte **na pasta pessoal**. Pendrives em FAT/exFAT não guardam as permissões do Linux, por isso não instale direto do pendrive:
   ```bash
   ls /media/$USER/                      # mostra o nome do pendrive, ex.: MEUPENDRIVE
   cp /media/$USER/MEUPENDRIVE/ocioso-pi-main.zip ~/
   cd ~ && unzip ocioso-pi-main.zip && cd ocioso-pi-main
   sudo bash install.sh
   ```

O ocioso-pi não precisa baixar nada.

## Conferir se funcionou

```bash
systemctl is-active ocioso-pi        # deve mostrar: active
journalctl -u ocioso-pi -n 20        # deve mostrar "ocioso-pi 1.0.0 iniciado" e "monitorando /dev/input/...: <nome do teclado>"
```

Se o seu teclado, mouse ou leitor **não** aparecer na lista "monitorando", ele não vai contar como uso. Veja [Problemas comuns](#problemas-comuns).

## Testar sem esperar 40 minutos

Este teste não reinicia a placa:

```bash
sudo IDLE_MINUTES=0.5 DRY_RUN=1 python3 /usr/local/bin/ocioso-pi.py
```

1. Não toque em nada por 30 s. Deve aparecer `0.5 min sem atividade -> reiniciando`.
2. Mexa o mouse e a contagem recomeça.
3. Saia com `Ctrl+C`.

## O que o instalador altera no sistema

| Arquivo | O quê |
|---|---|
| `/usr/local/bin/ocioso-pi.py` | o programa |
| `/etc/systemd/system/ocioso-pi.service` | o serviço, ativado para iniciar no boot |
| `/etc/default/ocioso-pi` | a configuração. **Só é criada na primeira vez**: numa atualização, a sua é mantida. |

Nada mais é alterado.

## Atualizar

```bash
cd ocioso-pi && git pull && sudo bash install.sh
```

Sem git, baixe o .zip de novo (opção B ou C) e rode o `install.sh`. A configuração é mantida.

## Desinstalar

```bash
sudo bash uninstall.sh          # remove o programa e o serviço; mantém /etc/default/ocioso-pi
sudo bash uninstall.sh --tudo   # remove também a configuração
```

## Problemas comuns

| Sintoma | Solução |
|---|---|
| `ERRO: rode com sudo` | Use `sudo bash install.sh` (com `bash`). |
| `Permission denied` ao rodar direto do pendrive | Copie para a pasta pessoal antes (opção C, passo 3). |
| A placa reinicia mesmo com gente usando | `journalctl -u ocioso-pi -n 50`: o dispositivo usado aparece em "monitorando"? Se não aparece, pode estar na exclusão (`EXCLUDE_DEVICES`) ou ter sido conectado num hub com defeito. |
| A placa **nunca** reinicia | Algum dispositivo pode estar mandando eventos sozinho (tecla presa, leitor com defeito). Desconecte um de cada vez e observe o log. |
| Quero outro tempo | `sudo nano /etc/default/ocioso-pi`, altere `IDLE_MINUTES` e rode `sudo systemctl restart ocioso-pi`. |
| `AVISO: IDLE_MINUTES=... menor que o minimo` | Fora do teste o mínimo é 5 minutos. Para testar com menos, use `DRY_RUN=1`. |
