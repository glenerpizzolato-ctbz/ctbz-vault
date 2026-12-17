---
name: 2026-12-17-pipeline-atendimento-canais-admin
description: "Aceleração da pipeline do atendimento-canais-admin: vitest em vmThreads e test-vitest sem esperar o build, com evidência medida no CI"
metadata:
  type: project
tags:
  - performance
titulo: "Pipeline do atendimento-canais-admin mais rápida e com log legível"
data: 2026-12-17
periodo: 2026QD3
categorias:
  - qualidade
impacto: medio
fontes:
  - "[[PRD-183208]]"
  - "[[pipeline-tempo-atendimento-canais-admin]]"
---

## Contexto

O `test-vitest` (mediana de 756 s em 129 execuções, entre 09 e 16/12/2026) era o gargalo das pipelines do admin. O log passava de 4 MB e o GitLab cortava o resumo, as falhas e a cobertura.

## O que fiz

Levantei a causa, que era o overhead por arquivo e não o tempo de teste. Passei o projeto `node` do vitest para `vmThreads` (MR !288) e fiz o `test-vitest` deixar de esperar o `build`, com cache por lock e reporter `dot` (`pipeline`!3981). Validei no CI com um MR descartável, em rodadas com cache frio e quente, e comparei com a linha de base.

## Resultado

- `test-vitest`: mediana de 756 s na linha de base; depois, 581 a 610 s nas rodadas sem disputa de runner e 685 s com cache quente. O teste passa a começar junto com o `build`, cerca de 70 s a menos no caminho crítico.
- Nada quebrou: mesmos 18.484 testes, 0 falhas e cobertura idêntica (38.560 de 38.619 linhas).
- Log de 4,19 MB cortado para 0,89 MB, com o resumo. A cobertura do job, antes `null`, voltou (99,82%).
- A meta de menos de 8 min ainda não foi atingida: o próximo passo é o sharding.

## Evidências

- [[pipeline-tempo-atendimento-canais-admin]] (tabela antes × depois), [[PRD-183208]], MR !288, `pipeline`!3981.
