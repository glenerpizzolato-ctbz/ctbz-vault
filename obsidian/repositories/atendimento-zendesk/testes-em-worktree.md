---
name: testes-em-worktree
description: "Como rodar jest/eslint/prettier do atendimento-zendesk numa worktree (atendimento-zendesk.wt/*) sem node_modules"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - testes
---

# Testes em worktree do atendimento-zendesk

As worktrees em `~/repositories/atendimento-zendesk.wt/<nome>/` não têm `node_modules`. Com isso, o `npx jest` baixa um jest avulso e falha com "Module ts-jest in the transform option was not found". Ele ainda deixa uma pasta `node_modules/.cache` na worktree.

Para rodar os testes:

1. Apagar o `node_modules` que o npx tenha deixado (se existir) e criar um symlink **absoluto**: `ln -s ~/repositories/atendimento-zendesk/node_modules node_modules`. Se a pasta já existir, o `ln -s` cria o link dentro dela, sem dar erro.
2. Rodar `node_modules/.bin/jest --maxWorkers=10% <caminho>`. Para o lint, `node_modules/.bin/eslint <arquivos>`. Para a formatação, `node_modules/.bin/prettier --check <arquivos>`.
3. Remover o symlink ao terminar (`rm node_modules`) para não sujar o `git status`.

Falhas que já existem no master (em 2026-10-30, sem relação com mudanças): `notificacao-empresa-2fa-producer.service.spec.ts`, `marcar-ativos-workflow-recebidas.service.spec.ts` e `marcar-mensagem-ativa-recebido.service.spec.ts`.

## Cobertura de 100% no job test do MR

O job `test` da pipeline exige cobertura global de **100% em branches** (além de statements, funções e linhas). Um único branch descoberto, como um `?? {}` ou `?.` sem teste do caso vazio, derruba o job mesmo com todos os testes passando: o log mostra `Jest: "global" coverage threshold for branches (100%) not met: 99.98%`. Para achar o culpado, procurar no log a tabela de cobertura com algum valor abaixo de 100 (a última coluna traz a linha). Para conferir localmente só os arquivos alterados: `node_modules/.bin/jest --coverage --coverageReporters=text --coverageThreshold='{}' --collectCoverageFrom='**/<arquivo>.ts' <specs>`. O glob do `collectCoverageFrom` é relativo ao `rootDir` (`src`), então `src/...` não casa e a tabela sai vazia; usar `**/`.

## Worktree com `node_modules` próprio e incompleto (02/12/2026)

Worktrees criadas pelo BahCode já vêm com `node_modules` copiado, mas ele pode estar desatualizado (ex: sem o `pg`, e os testes do painel-assessor falham com "Cannot find module 'pg'"). O `pnpm` global (11.x) recusa instalar sem TTY (`ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY`) e não lê o lockfile 9.0; usar a versão do Dockerfile: `CI=true npx -y pnpm@9.15.9 install --frozen-lockfile` (~15 s).
