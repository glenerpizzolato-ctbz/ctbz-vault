---
name: job-de-migration-com-pnpm-install
description: "migrations-run-* de repo Node/pnpm falha no before_script ('packages field missing or empty', depois EACCES ao recriar node_modules, depois 'Failed to switch pnpm'): o CUSTOM_JOB_DB_MIGRATION_BEFORE_SCRIPT não deve rodar pnpm install na imagem contabilizeidevops/node:22 (pnpm 9); o node_modules vem do cache. A config fica no repo ctbz/devops/recursos/pipeline (custom/<grupo>/<repo>.yml) e o sync (JOB_SYNC_VARIABLES) sobrescreve as variáveis do projeto"
metadata:
  type: reference
tags:
  - ci
  - pnpm
  - migration
criado_em: 2026-12-18
---

# Job de migration quebrando no `pnpm install` do before_script

## Sintomas (em sequência, conforme se tenta "corrigir" no repo)

1. `ERROR packages field missing or empty` logo no `eval $CUSTOM_JOB_DB_MIGRATION_BEFORE_SCRIPT`.
2. Com `packages: ['.']` no `pnpm-workspace.yaml`: `Recreating …/node_modules` e `EACCES: permission denied, unlink '…/node_modules/.bin/biome'`.
3. Com `manage-package-manager-versions=true` no `.npmrc`: `Failed to switch pnpm to v11.1.3 … ENOENT` e o job fica parado sem log até alguém cancelar.

Build, lint e testes passam; só o job de migration quebra.

## Causa real

- O job de migration roda na imagem `contabilizeidevops/node:22`, que traz **pnpm 9** e ignora o `packageManager` do `package.json`. O build roda em `node:24-alpine` com `npm i -g pnpm@${PNPM_VERSION}`, por isso funciona lá.
- O job **não precisa instalar nada**: ele restaura o `node_modules` do cache `dependencies` (montado pelo pnpm do build) e roda `npm run db:migrate` (drizzle-kit dos devDependencies). Rodar `pnpm install` com o pnpm 9 por cima desse cache é o que quebra.
- As variáveis `CUSTOM_JOB_*` do projeto vêm do repo **`ctbz/devops/recursos/pipeline`** (`~/repositories/pipeline`), arquivo `custom/ctbz/<grupo>/<repo>.yml` (+ `.dev.yml`/`.prd.yml`). Um merge que altera esse arquivo dispara o sync (`JOB_SYNC_VARIABLES` no audit log do projeto, evento `ci_variable_updated`), que regrava as variáveis com o valor do arquivo. Ajuste manual na variável do GitLab é desfeito no próximo sync.

## Caso bots-api (2026-12-18)

O `bots-api.yml` tinha `pnpm install --frozen-lockfile` no `CUSTOM_JOB_DB_MIGRATION_BEFORE_SCRIPT` desde a criação (`c685d5d5f`, 2025-11-11), mas a variável do projeto estava sem ele (os logs de ago/2026 até 18/12 18:18 vão direto ao `PREPARE_SA_SCRIPT`). O commit `37ffeec1e` (2026-12-18 16:13, só `LIVENESS_PROBE_PATH`) disparou o sync às 19:25 e trouxe o `pnpm install` para a variável. Dois MRs no bots-api (!173 `packages`, !174 `manage-package-manager-versions`) atacaram o sintoma e não resolveram; o !174 foi revertido no !175. Correção real: ctbz/devops/recursos/pipeline!4017 (tira o `pnpm install` do `bots-api.yml`).

Valor certo, igual ao dos repos irmãos de mesmo stack (pnpm + drizzle + `node:22`), com migration passando: zendesk-agents usa `source ~/.shrc && append_token_to_dot_npmrc && eval $PREPARE_SA_SCRIPT`; contato-service e survey-service usam `source ~/.shrc && eval $PREPARE_SA_SCRIPT`. Dos 12 projetos de `ctbz/experts` com job de migration, só o bots-api tinha `pnpm install` nele.

## Como diagnosticar

- Comparar o trace do job que passou com o que falhou a partir de `$ eval $CUSTOM_JOB_DB_MIGRATION_BEFORE_SCRIPT`: se mudou o que roda, a variável mudou.
- `glab api "projects/:id/audit_events"` → `ci_variable_updated` por `JOB_SYNC_VARIABLES` e o horário.
- `git log` do `custom/…/<repo>.yml` no repo pipeline perto desse horário.
- Comparar com irmãos: `glab api "projects/<id>/variables?per_page=100"` (`CUSTOM_JOB_DB_MIGRATION_*`).
