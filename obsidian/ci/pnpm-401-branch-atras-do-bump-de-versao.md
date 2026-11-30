---
name: pnpm-401-branch-atras-do-bump-de-versao
description: "lint e test-vitest falham com ERR_PNPM_FETCH_401 no registro privado (@contabilizei-private) e 'Lockfile failed supply-chain policy check' quando a branch do MR ficou atrás do bump automático de versão da master: o pnpm vê o package.json diferente do instalado e reinstala num job sem token"
metadata:
  type: reference
tags:
  - ci
  - pnpm
criado_em: 2026-11-30
---

# pnpm: 401 no lint/test quando a branch está atrás do bump de versão

## Sintoma

No MR, `build` passa e `lint` e `test-vitest` falham logo depois de `eval $CUSTOM_JOB_LINT_SCRIPT`, sem chegar a rodar o comando:

```
? Verifying lockfile against supply-chain policies (791 entries)...
✗ Lockfile failed supply-chain policy check
[ERR_PNPM_FETCH_401] GET https://us-central1-npm.pkg.dev/contabilizei-tools-production/npm/@contabilizei-private%2F...: Unauthorized - 401
No authorization header was set for the request.
    at runDepsStatusCheck
```

O mesmo commit pode ter passado minutos antes, numa pipeline anterior.

## Causa

O pnpm 11 confere o estado das dependências antes de `pnpm <script>` (`runDepsStatusCheck`). Se o `package.json` difere do que está instalado no `node_modules` (vindo do cache/artefato), ele roda `pnpm install`, que verifica o lockfile contra o registro. Os jobs de lint e test não têm o token do Artifact Registry, só o `build` tem, e daí vem o 401.

O gatilho comum é o **bump automático de versão** (`chore: versão incrementada no package.json [skip ci]`) que a pipeline faz na `master` depois de cada merge: uma branch criada antes do merge fica com a versão antiga (ex: `0.1.4` contra `0.1.6`). Visto no zendeskapp-warnings-and-messages !7, depois do merge do !6. Reproduz localmente mudando só o `"version"` e rodando `pnpm typecheck`: aparece o "Verifying lockfile…".

## Correção

Rebasear a branch sobre a `master` atual (`git rebase --onto origin/master <base antiga>`) e dar push: com a mesma versão, o pnpm não reinstala. Em corrente de MRs, rebasear o próximo da fila depois de cada merge. Correção de fundo (fora do repo): o job de lint/test do componente de pipeline ter o mesmo token do `build`, ou desligar a checagem (`verifyDepsBeforeRun`) no CI.

Relacionadas: [[sonar-excecoes-e-mr-encadeado]].
