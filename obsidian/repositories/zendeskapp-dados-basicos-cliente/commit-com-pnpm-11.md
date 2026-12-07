---
name: commit-com-pnpm-11
description: "Commit no zendeskapp-dados-basicos-cliente falha no pre-commit com o pnpm 11 da máquina (lockfile v6 do pnpm 8): como commitar sem estragar o lockfile"
metadata:
  type: reference
tags:
  - zendeskapp-dados-basicos-cliente
  - pnpm
  - husky
  - armadilha
atualizado_em: 2026-12-07
---

# Commit com o pnpm 11 da máquina

O repo usa lockfile v6 (pnpm 8) e não fixa `packageManager`, então o `pnpm` que roda é o do corepack (hoje 11.x). O pre-commit (`npx lint-staged` → `pnpm run test:pre-commit`) quebra: o pnpm 11 faz o `verifyDepsBeforeRun`, tenta um `pnpm install`, recusa o lockfile ("not compatible with current pnpm"), cria `pnpm-workspace.yaml` com `allowBuilds: esbuild` e falha com `ERR_PNPM_IGNORED_BUILDS`.

- Para commitar: `export pnpm_config_verify_deps_before_run=false` antes do `git commit` (com o prefixo `npm_config_` não funciona). Pôr um shim do pnpm 8 no `PATH` não adianta: o `npx` do hook põe o bin do node, onde está o shim do corepack, na frente.
- Depois de qualquer `pnpm` 11: `rm -f pnpm-workspace.yaml` e `git checkout pnpm-lock.yaml` se ele mudou. Para rodar testes direto: `./node_modules/.bin/vitest` ou `corepack pnpm@8.15.9 run …`.
- O commitlint (`config-conventional`) limita o corpo do commit a 100 colunas: aqui o corpo precisa ser quebrado.
- Adicionar dependência: `corepack pnpm@8.15.9 add <pacote>` falha se o `node_modules` foi instalado pelo pnpm 11 (store `v11`, "reinstall your dependencies"). Mova o `node_modules` para fora, rode `corepack pnpm@8.15.9 install --frozen-lockfile` e depois o `add`. O lockfile continua na v6.
- Commit parcial: o lint-staged esconde as mudanças não staged antes de rodar `tsc` e vitest. Se o commit leva só parte de um arquivo, mas arquivos novos não rastreados dependem do resto, o hook falha. Nesse caso, commitar tudo junto ou rastrear os arquivos novos no mesmo commit.
