---
name: relacionamento-service-latencia-e-acesso-interno
description: "relacionamento-service em prd: URL interna sem porta (crm-prd, porta 80), como medir a latência pelo httpRequest.latency dos logs do container e os números de 30/11 a 07/12/2026 (p99 ~50 ms, episódio de até 100 s em 01-02/12)"
metadata:
  type: reference
tags:
  - relacionamento-service
  - latencia
  - logging
atualizado_em: 2026-12-07
---

# relacionamento-service: latência e acesso interno

## Acesso dentro do cluster

- URL interna: `http://relacionamento-service.crm-prd.svc.cluster.local` (dev: `crm-dev`), **sem porta** (Service na 80). Confirmado sem VPN, pelos próprios logs do serviço: as requisições chegam com essa `requestUrl`.
- As rotas de leitura `GET /api/especificidades/{empresaId}` e `GET /api/minuciosos/{empresaId}` não têm guard. Hoje o app antigo do Dados do Cliente as chama pelo gateway legado, que repassa para a URL interna (o `userAgent` é o Chrome do agente), a ~800 req/min no pico.

## Como medir a latência (sem VPN)

O container loga uma linha por requisição (`jsonPayload.name = "REQUEST"`) com `httpRequest.latency` e `httpRequest.status`, no projeto `contabilizei-prod-01`:

```sh
gcloud logging read 'resource.type="k8s_container" AND resource.labels.namespace_name="crm-prd" AND resource.labels.container_name="relacionamento-service" AND jsonPayload.name="REQUEST" AND httpRequest.requestMethod="GET" AND jsonPayload.path=~"^/api/minuciosos/[0-9]+$"' \
  --project contabilizei-prod-01 --freshness=7d --limit=3000 --format='value(timestamp,jsonPayload.path,httpRequest.latency,httpRequest.status)'
```

- O volume é alto (40 mil linhas ≈ 50 min): para percentis, amostrar janelas de pico (`timestamp>=… AND timestamp<…`) de vários dias. Para a cauda, filtrar `httpRequest.latency>="2.5s"` nos 7 dias inteiros, que volta poucas linhas.

## Números (30/11 a 07/12/2026)

Amostra de 51 mil requisições em janelas de pico (13h, 17h e 20h UTC de 6 dias):

| Rota | p50 | p95 | p99 | p99,9 | máx |
| --- | --- | --- | --- | --- | --- |
| especificidades | 10 ms | 20 ms | 30 ms | 80 ms | 1,03 s |
| minuciosos | 10 ms | 30 ms | 70 ms | 420 ms | 1,01 s |

Cauda nos 7 dias inteiros: 324 requisições ≥ 1 s, 93 ≥ 2,5 s, 59 ≥ 5 s, 34 ≥ 10 s, 16 ≥ 30 s. Quase todas as lentas ficaram num episódio de 01/12 18h a 02/12 10h UTC (até 100 s, duas com 500); fora dele, nada acima de ~1 s.

Usado para escolher o timeout do client do atendimento-zendesk (PRD-181297): ficou em 60 s por decisão do Glener, até revisar com estes números. Ver [[dependencias-relacionamento-service]].
