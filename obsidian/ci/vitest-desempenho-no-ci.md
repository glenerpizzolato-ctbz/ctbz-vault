---
name: vitest-desempenho-no-ci
description: "Vitest lento no CI (componente ci-cd): pod vê 4 CPUs sem cota e disputa o nó; pool threads com isolamento custa caro em import/transform e vmThreads acelera ~5× (com exceções); reporter verbose estoura 4 MB de log; semgrep varre os *.test.ts"
metadata:
  type: reference
tags:
  - ci
  - vitest
  - desempenho
---

# Vitest lento no CI

Levantado em 16/12/2026 no `atendimento-canais-admin` (1.272 arquivos de teste, ~12 min de `test-vitest`). Ver [[pipeline-tempo-atendimento-canais-admin]].

- **Onde vai o tempo**: o junit soma só o tempo dos testes; compare com a duração do job. Lá eram 259 s de teste em ~12 min de job: o resto é overhead por arquivo (import, transform, ambiente, coverage). O `Duration` do vitest no fim do log dá a divisão (`import %`, `transform %`...).
- **CPU**: no runner `internal` o pod vê 4 CPUs sem cota (o vitest abre 3 workers) e divide o nó; a mesma suíte presa a 4 CPUs local (`taskset -c 0-3 npx vitest run`) é ~2,3× mais rápida. O `aida-front` loga isso no CI (`[vitest] CPUs vistas: ...`). Ir para o `internal-custom` sozinho não resolveu no `aida-front`.
- **Pool**: projeto em `environment: node` com `pool: threads` (isolamento por arquivo) reimporta e retransforma tudo a cada arquivo. Trocar para `vmThreads` derrubou o projeto node de 135 s para 28 s; quebram arquivos que dependem de `instanceof` entre realms (Blob/ArrayBuffer com jszip) ou timers de timeout reais. Esses ficam num projeto à parte com `pool: threads`. `isolate: false` quebra muito mais (estado compartilhado); `deps.optimizer` não fez diferença; trocar o DOM de `vmThreads` para `threads` deixou bem mais lento.
- **Log**: o `ctbz-check sonar-vitest` exige `reporters` com `verbose` no config ([[ctbz-check-sonar-vitest]]); com milhares de testes o log passa de 4 MB e o GitLab corta antes do resumo e das falhas. Trocar o reporter pela linha de comando no `CUSTOM_JOB_TEST_SCRIPT` (`npm run test -- --reporter=dot --reporter=junit --outputFile.junit=coverage/junit-coverage.xml`) não mexe no config lido pelo checker.
- **Coverage some quando falha**: com teste falhando o vitest não grava o `coverage/`; para comparar coverage entre variantes, a suíte tem que passar inteira.
- **semgrep-sast**: o `SAST_EXCLUDED_PATHS` padrão (`spec, test, tests, tmp`) não pega `*.test.ts(x)` ao lado do código; ele varre os testes com 1 CPU (6–13 min no admin).
