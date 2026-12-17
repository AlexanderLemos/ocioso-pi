# ocioso-pi ⏳

🇧🇷 Português · [🇺🇸 English](README.en.md)

Reinicia o Raspberry Pi quando ele fica **ocioso**: depois de **40 minutos** (configurável) **sem ninguém usar o teclado, o mouse ou o leitor de código de barras**.

É útil em quiosques, painéis de TV e terminais de chão de fábrica, que precisam voltar ao estado limpo sozinhos quando ficam parados (navegador travado, sessão esquecida aberta, memória acumulada).

- Roda como **serviço do systemd**, desde o boot, sem precisar de tela nem de usuário logado.
- **Sem dependências:** só Python 3, que já vem no Raspberry Pi OS.
- O reinício é **limpo** (`systemctl reboot`): os outros serviços são encerrados direito.
- Funciona junto com o [sentinela-pi](https://github.com/AlexanderLemos/sentinela-pi), que registra cada reinício como "Reinício automático do ocioso-pi".

## Instalação rápida

```bash
git clone https://github.com/AlexanderLemos/ocioso-pi.git
cd ocioso-pi
sudo bash install.sh
```

O instalador **mostra tudo o que vai mudar e pede confirmação** antes. Para só ver, sem mudar nada: `bash install.sh --simular`.

➡️ Passo a passo completo, instalação sem internet e solução de problemas: **[INSTALACAO.md](INSTALACAO.md)**

## Configuração

Arquivo `/etc/default/ocioso-pi`. Depois de alterar: `sudo systemctl restart ocioso-pi`.

| Opção | Padrão | O que faz |
|---|---|---|
| `IDLE_MINUTES` | `40` | Minutos sem uso antes de reiniciar. **Mínimo 5**, para a placa não entrar em ciclo de reinícios. |
| `EXCLUDE_DEVICES` | `vc4-hdmi` | Trechos de nome de dispositivos a ignorar, separados por vírgula. |
| `DRY_RUN` | `0` | `1` = só registra no log e não reinicia (teste). Neste modo vale qualquer tempo, ex.: `0.5`. |

## Comandos úteis

| Para... | Comando |
|---|---|
| Ver o log ao vivo | `journalctl -u ocioso-pi -f` |
| Ver se está ativo | `systemctl status ocioso-pi` |
| Testar sem reiniciar (30 s) | `sudo IDLE_MINUTES=0.5 DRY_RUN=1 python3 /usr/local/bin/ocioso-pi.py` |
| Pausar até o próximo boot | `sudo systemctl stop ocioso-pi` |
| Desligar de vez | `sudo systemctl disable --now ocioso-pi` |

## Como funciona

1. Abre os dispositivos de entrada do kernel (`/dev/input/event*`), exceto os da lista de exclusão.
2. Conta como uso: tecla, clique e leitura de código (`EV_KEY`), movimento do mouse (`EV_REL`) e toque na tela (`EV_ABS`).
3. A cada 10 s procura dispositivos conectados depois do boot.
4. Mede o tempo com relógio monótono, então não é afetado por mudanças de hora.
5. Ao atingir o limite, registra `X min sem atividade -> reiniciando` e reinicia. Se o reinício não acontecer, tenta de novo a cada 60 s.

**Não conta como uso:** acesso por SSH, programas rodando, rede, impressão ou Docker.

## Privacidade e segurança

- O ocioso-pi **não guarda nem registra o que foi digitado ou lido**. Ele só verifica *se* houve um evento e descarta o conteúdo na hora. O código está em [`has_activity()`](ocioso-pi.py).
- Roda como root porque precisa ler `/dev/input` e pedir o reinício. O serviço é **isolado pelo systemd**:
  - sem rede (`PrivateNetwork`);
  - sistema de arquivos só leitura (`ProtectSystem=strict`);
  - sem acesso a `/home`;
  - acesso **só leitura** e só aos dispositivos de entrada (`DeviceAllow=char-input r`).
- Para relatar uma falha de segurança, veja [SECURITY.md](SECURITY.md).

## Pontos de atenção

- Numa operação longa sem ninguém tocar na placa, ela reinicia a cada `IDLE_MINUTES`.
- Não há aviso na tela antes de reiniciar: trabalho não salvo é perdido.
- Um dispositivo "falando sozinho" (tecla presa, leitor com defeito) impede o reinício.
- Sem nenhum teclado, mouse ou leitor conectado, a placa reinicia a cada `IDLE_MINUTES`.

## Licença

[MIT](LICENSE) © 2026 AlexanderLemos
