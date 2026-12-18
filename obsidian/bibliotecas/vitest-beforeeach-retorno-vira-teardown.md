---
name: vitest-beforeeach-retorno-vira-teardown
description: "Vitest: função retornada pelo beforeEach é executada como teardown depois do teste; arrow curta com mockReset() chama o mock e quebra o teste com o erro dele"
metadata:
  type: reference
tags:
  - bibliotecas
  - vitest
  - tests
---

# Vitest: retorno do `beforeEach` vira teardown

**Sintoma**: o corpo do teste termina (asserções passam, a rejeição foi tratada), mas o teste falha com o erro que o próprio mock rejeita (ex: `Error: Can't reach database server`, stack apontando para o `new Error` do teste).

**Causa**: no Vitest, se o `beforeEach` retornar uma função, ela é tratada como cleanup e chamada depois do teste. `beforeEach(() => mock.mockReset())` devolve o próprio mock (o `mockReset` retorna o spy), então o Vitest chama o mock depois do teste e, com `mockRejectedValue`, a rejeição derruba o teste.

**Correção**: usar chaves (`beforeEach(() => { mock.mockReset(); })`) ou dispensar o `beforeEach` quando o config já tem `clearMocks: true` e cada teste define a implementação que usa.

Descoberto no experts-nfs (IP-4632, spec do `DatabaseModule`), em 2026-12-18.
