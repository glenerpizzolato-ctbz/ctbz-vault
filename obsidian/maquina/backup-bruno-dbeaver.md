---
name: backup-bruno-dbeaver
description: Backup e restauração da configuração do Bruno e do DBeaver da máquina CTBZ no ctbz-vault (config/bruno, config/dbeaver), reaproveitando os scripts sync.py do dotfiles
metadata:
  type: reference
tags:
  - bruno
  - dbeaver
  - maquina
---

# Backup do Bruno e do DBeaver (CTBZ)

A configuração do Bruno (`~/.config/bruno`) e do DBeaver (`~/.local/share/DBeaverData/workspace6`) da máquina CTBZ fica versionada no `~/ctbz-vault/config/` (uso em `config/README.md`), separada da cópia pessoal do dotfiles por ter conexões e scripts SQL da companhia.

- **Salvar**: `~/ctbz-vault/config/bruno/sync.sh export` e `~/ctbz-vault/config/dbeaver/sync.sh export`, depois commitar o `ctbz-vault`. Rodar de novo sempre que criar conexão, collection ou script SQL que valha guardar.
- **Restaurar** (notebook novo): clonar `~/dotfiles` e `~/ctbz-vault`, abrir cada app uma vez e fechar, rodar `sync.sh import` (`--replace` em instalação limpa) e preencher usuários/senhas.
- **Código único**: os `sync.sh` só chamam `~/dotfiles/.config/<app>/sync.py` com `BRUNO_SAVED_DIR`/`DBEAVER_SAVED_DIR` apontando para a pasta do vault. Corrigir o script sempre no dotfiles.
- **Linux nativo**: sem WSL, o import do Bruno usa os caminhos Linux direto (sem o prefixo `//wsl.localhost/<distro>`) e a checagem de app aberto usa `pgrep -ix bruno|dbeaver`.

## O que fica de fora

`secrets.json`, cookies e `bruno.db` do Bruno; `credentials-config.json`, `drivers/` e logs do DBeaver. As credenciais dos bancos são as do `~/.pgpass`/DBeaver (ver [[_db-indice]]).

No retrato de 2026-12-21: Bruno com 30 collections no workspace (55 caminhos únicos) e DBeaver com 28 conexões e 91 scripts SQL.
