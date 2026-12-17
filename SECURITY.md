# Segurança · Security

## 🇧🇷 Relatar uma vulnerabilidade

**Não abra uma issue pública.** Use o relato privado do GitHub: aba **Security › Report a vulnerability** deste repositório ([link direto](https://github.com/AlexanderLemos/ocioso-pi/security/advisories/new)).

Inclua a versão, o modelo da placa e do sistema e os passos para reproduzir. Você recebe uma resposta assim que possível. Correções de segurança saem na versão mais recente.

## 🇺🇸 Reporting a vulnerability

**Do not open a public issue.** Use GitHub private reporting: this repository's **Security › Report a vulnerability** tab ([direct link](https://github.com/AlexanderLemos/ocioso-pi/security/advisories/new)).

Include the version, board/OS model and steps to reproduce. You will get a reply as soon as possible. Security fixes are released on the latest version.

## Escopo · Scope

- 🇧🇷 O serviço roda como root, isolado pelo systemd (veja `ocioso-pi.service`), só lê `/dev/input` e nunca guarda o conteúdo das teclas.
- 🇺🇸 The service runs as root, sandboxed by systemd (see `ocioso-pi.service`), only reads `/dev/input` and never stores keystroke content.
