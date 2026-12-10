---
name: 2026-12-10-mass-assignment-rotas-mortas-agrupamento-guias
description: "Correção do achado de mass assignment (Farol P3) no microsservico-agrupamento-guias pela remoção do POST /notificacao e de mais 3 rotas REST sem consumidor, comprovada por logs do Kong, Pub/Sub e código, com E2E em dev"
metadata:
  type: project
tags:
  - performance
titulo: "microsservico-agrupamento-guias: mass assignment resolvido removendo rotas sem consumidor (Farol P3)"
data: 2026-12-10
periodo: 2026QD3
categorias: [seguranca]
impacto: medio
fontes: ["[[PRD-182055]]", "[[seguranca-farol-bfla-bola]]", "[[dependencias-microsservico-agrupamento-guias]]"]
---

# microsservico-agrupamento-guias: mass assignment resolvido removendo rotas sem consumidor (Farol P3)

## Contexto

O Farol apontou mass assignment (A04/A01, CWE-602): o `POST /notificacao` gravava a entidade `ControleNotificacao` direto do `@RequestBody`. Com uma chave de consumer do Kong, dava para ligar o diagnóstico de imposto de uma empresa a outra e lê-lo depois pelo bot. A correção sugerida era criar um DTO com allowlist de campos e restringir a rota ao produtor legítimo.

## O que fiz

- Antes de mexer, provei que a rota não tinha consumidor: zero chamadas no Kong de prd em 30 dias, nenhuma subscription com push para o serviço (as subscriptions são pull e os consumers chamam o service em processo) e nenhum repositório cita a rota. Com isso, a hipótese de que o Pub/Sub usava a rota foi descartada.
- Em vez do DTO, removi a rota, e no mesmo MR as outras 3 rotas REST sem uso (`POST /agrupamento-guias`, `POST /guia`, `GET /guia/{id}`), depois de cruzar as 14 rotas do serviço com os logs do Kong e o Cloud Scheduler.
- Documentei o risco real com o usuário: o REST não amplia o que o evento já permite (mesmos services e DTOs); a diferença é a credencial (chave estática do Kong, usável da internet, x identidade GCP no Pub/Sub).
- E2E em dev: rotas removidas com 404, rotas em uso sem regressão, agrupamento por evento gravando normalmente.

## Resultado

- Achado corrigido apagando 4 rotas (cerca de 250 linhas), sem código novo, sem quebrar nenhum chamador. 1187 testes OK e 11 de 11 checagens E2E em dev.
- Superfície exposta pela chave do Kong menor: 4 rotas a menos entre as 14 do serviço.

## Evidências

- MR !109 (`microsservico-agrupamento-guias`), card [[PRD-182055]] (sub-tasks PRD-182292 e PRD-182293, com as evidências E2E).
- Farol `fd:25592f72…`.
