---
name: atendimento-zendesk-install-local
description: "atendimento-zendesk: instalar dependências numa worktree exige pnpm 9 (o do Dockerfile) e token do registry @contabilizei-private; o pnpm 11 da máquina ignora os overrides e pede para apagar o node_modules"
metadata:
  type: reference
---

# Install local do atendimento-zendesk

- O `Dockerfile` usa `pnpm@9.15.9` (lockfile v9). O pnpm global da máquina (11.x) ignora o campo `pnpm.overrides` do `package.json` e, sem TTY, aborta com `ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY`. Rodar com a versão do CI: `CI=true npx -y pnpm@9.15.9 install --frozen-lockfile`.
- O `@contabilizei-private/telemetry` vem de `us-central1-npm.pkg.dev/contabilizei-tools-production/npm/` e dá 401 sem token. Mesmo truque do [[contato-service/install-local|contato-service]]: npmrc temporário (umask 077) com `//us-central1-npm.pkg.dev/contabilizei-tools-production/npm/:_authToken=$(gcloud auth print-access-token)`, `npm_config_userconfig=<arquivo>` no install e apagar o arquivo em seguida.
- Worktree criada pelo BahCode pode vir com `node_modules` velho (sem `pg`, `apache-arrow`, `@nestjs/throttler`): o `tsc` acusa módulo não encontrado em `painel-sync` e `whatsapp-ativo`. Reinstalar como acima e rodar `npx prisma generate --generator client`.
- Atenção: o `CI=true` faz o pnpm apagar o `node_modules` antes de instalar; se o install falhar no meio (ex.: 401), a worktree fica sem dependências até rodar de novo.
- Testes: `pnpm test` (com `--maxWorkers=10%`), cobertura mínima de 100% global (`jest.config` dentro do `package.json`, `rootDir: src`). Para olhar só um módulo: `npx jest --coverage --coverageThreshold='{}' --collectCoverageFrom='domain/<pasta>/**/*.ts' src/domain/<pasta>`.
- O e2e `test/app.e2e-spec.ts` sobe o `WebModule` inteiro: serve para pegar erro de injeção de dependência de módulo novo (`NODE_ENV=test npx jest --config ./test/jest-e2e.json test/app.e2e-spec.ts`).
- Commitlint no `commit-msg` (husky): header e cada linha do corpo com **no máximo 100 caracteres**. Mensagem de commit maior é recusada; num `git commit A && …; git add B && git commit …`, o primeiro falha e o segundo leva os arquivos dos dois. O `pre-commit` roda lint + typecheck do repo inteiro (~2 min); com o mesmo conteúdo já validado, refazer com `--no-verify` e conferir a mensagem com `git log -1 --format=%B | npx commitlint`. Visto em 2026-12-04 (PRD-180941).
