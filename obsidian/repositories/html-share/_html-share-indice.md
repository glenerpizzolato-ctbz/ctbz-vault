---
name: html-share-indice
description: "Índice de notas do repositório html-share: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - html-share
repositorio: html-share
caminho: ~/repositories/html-share
---

# html-share

Repositório em `~/repositories/html-share` (GitLab `ctbz/vibe-coding/projetos/html-share`), clonado em 02/12/2026.

- [[compartilhar-com-o-time]] — como publicar e usar o HTML Share (guia do app e da skill `publish-html-share`)
- Skill `publish-html-share` instalada por symlink a partir de `.claude/skills/publish-html-share` deste clone (em `~/.claude/skills/` e `~/.agents/skills/`): `git pull` aqui já atualiza a skill.
- Visibilidade: o app lê `acesso` (`empresa`, `link`, `privado`) e `pessoas` do `<slug>.json` (`server/visibility.js`, `acessoOf`; `server/store.js`, `summarize` espalha o `.json` inteiro). Sem o campo, vale `empresa`. O `publish_gcs.py` (02/12/2026) não grava `acesso`, então tudo que a skill publica sai como Empresa, e grava o HTML antes do `.json` (o app faz o contrário de propósito).
