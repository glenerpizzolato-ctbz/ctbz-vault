---
name: 2026-12-14-kong-bots-api-permissoes-por-consumer
description: "Kong do bots-api: fim do consumer totalmente liberado (8 rotas com ACL por permissão) e skill de regressão que valida cada consumer pelo tráfego real antes e depois do deploy"
metadata:
  type: project
tags:
  - performance
titulo: "Kong do bots-api: permissões por consumer e regressão pelo tráfego real"
data: 2026-12-14
periodo: 2026QD3
categorias: [seguranca, ia, processo]
impacto: medio
fontes: ["[[PRD-182418]]", "[[bots-api-kong-permissoes]]", "[[testar-permissoes-por-consumer]]"]
---

# Kong do bots-api: permissões por consumer e regressão pelo tráfego real

## Contexto

Os 10 consumers do bots-api no Kong tinham acesso a todas as rotas S2S (grupo único `bots-api`), mas só 18 das 120 combinações consumer × grupo eram usadas.

## O que fiz

- MR !718 do kong-config (Fase 1): 8 rotas com `key-auth` + `acl` próprios e cada consumer só com os grupos que usa, em dev e prd.
- Criei a skill `test-kong-consumer-permissions`, que serve a qualquer serviço do kong-config. Ela roda sondas por rota (401/403/serviço) e cruza o tráfego real de cada consumer no log do Kong com o YAML, mostrando o que seria negado antes de aplicar em prd.
- Achei que a coleção Bruno do bots-api usa a chave do `contabilizei-agents` (dev e prd) no lugar da do bruno-experts, e que o deploy de prd do merge não tinha sido aplicado (job manual).

- Ao preparar a evidência para o Farol, percebi que a Fase 1 sozinha não fechava o achado `fd:b509c3ad…`, porque a catch-all ainda liberava as escritas de horários para qualquer consumer. Em vez de registrar a evidência e pedir `Resolvido`, abri a Fase 2: card PRD-182731 e MR !738, que remove a catch-all, o grupo `bots-api` e o bruno-experts de prd.

## Resultado

- Dev: 29 de 29 sondas OK. Os 11 bloqueios do Kong batem com os 11 previstos pelo YAML.
- Prd: das 14.144 chamadas reais de 8 consumers, 0 seriam negadas pela config nova e 0 dependem da catch-all. Com isso, o deploy de prd e a Fase 2 ficaram com risco medido.

## Evidências

- Jira: PRD-182418, comentário de evidência na sub-task PRD-182424
- MR: https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/718 (Fase 1) · https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/738 (Fase 2, [[PRD-182731]])
- [[bots-api-kong-permissoes]] · [[testar-permissoes-por-consumer]]
