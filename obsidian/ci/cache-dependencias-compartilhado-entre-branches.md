---
name: cache-dependencias-compartilhado-entre-branches
description: "Componente de pipeline ci-cd: o cache dependencies-protected tem uma chave só para todas as branches; pipelines simultâneas de branches com dependências diferentes sobrescrevem o cache e o test-vitest falha com 'Failed to resolve import'"
metadata:
  type: reference
tags:
  - ci
  - gitlab
  - pnpm
  - armadilha
atualizado_em: 2026-12-07
---

# Cache de dependências compartilhado entre branches

**Sintoma:** o job `test-vitest` falha com `Failed to resolve import "<pacote>"` logo depois de o MR adicionar uma dependência, embora o `build` da mesma pipeline tenha instalado o pacote (`+ <pacote> <versão>` no log).

**Causa:** no componente `ctbz/devops/recursos/pipeline/ci-cd`, o cache de `node_modules` usa a chave fixa `dependencies-protected`, igual para todas as branches. O `build` instala e salva o cache, e o `test-vitest` só restaura esse cache. Quando várias pipelines rodam ao mesmo tempo, como numa corrente de MRs aberta de uma vez, uma branch sem a dependência nova pode salvar o cache entre o `build` e o `test` de outra. O teste então baixa um `node_modules` sem o pacote.

**Como resolver:** rodar de novo a pipeline do MR quando as outras terminarem, uma de cada vez: `glab api -X POST "projects/:id/merge_requests/<iid>/pipelines"`. Não há o que mudar no código.

**Como evitar:** numa corrente em que uma parte adiciona dependência, abrir os MRs seguintes depois que a pipeline dela terminar, ou rodar de novo só os que falharem.

Visto em 07/12/2026 no `zendeskapp-dados-basicos-cliente`, nos MRs !18 a !20 do [[PRD-180706]], depois que o !18 adicionou o `@zendeskgarden/react-tabs`.
