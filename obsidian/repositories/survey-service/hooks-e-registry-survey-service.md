---
name: hooks-e-registry-survey-service
description: "survey-service: os git hooks (tooling/git-hooks) rodam typecheck + lint no commit e a suíte inteira no push; precisam do Node 26 e do token do Artifact Registry para o pnpm install"
metadata:
  type: reference
tags:
  - survey-service
---

# Hooks e registry privado (survey-service)

- `core.hooksPath` = `tooling/git-hooks` (o `prepare` do `pnpm install` configura). **pre-commit:** `pnpm typecheck && pnpm lint` (e marca o tree como verde); **pre-push:** pula o estático se o tree já passou no pre-commit e roda `pnpm test` (68 arquivos, 544 testes, ~40 s em 09/12/2026, com o Postgres do compose).
- Numa worktree nova sem `node_modules`, o hook tenta `pnpm install` e dá **401** em `@contabilizei-private/*` (`us-central1-npm.pkg.dev/contabilizei-tools-production/npm/`): o `.npmrc` do repo não tem token (o `AGENTS.md` manda anexar a linha do token, sem commitar).
- Sem mexer no repo: npmrc temporário (permissão 600) com o `.npmrc` do repo + `//us-central1-npm.pkg.dev/contabilizei-tools-production/npm/:_authToken=$(gcloud auth print-access-token)`, e rodar com `npm_config_userconfig=<arquivo>`; apagar no fim. Mesmo truque do contato-service ([[install-local]]).
- **Node 26** (`engines`; roda TS direto, sem build): `PATH=~/.nvm/versions/node/v26.3.0/bin:$PATH` antes do `pnpm install`, do `git commit` e do `git push`. Com o Node 22 o pnpm avisa `Unsupported engine`.
