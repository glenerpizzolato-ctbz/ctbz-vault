---
name: kong-prd-logs-formato
description: Logs de acesso do Kong de prd no Cloud Logging mudaram de texto (sem consumer) para JSON (com consumer) em 2026-11-25; consulta que pega só um formato perde parte da janela
metadata:
  type: reference
tags:
  - infra
  - kong
  - armadilha
---

# Logs do Kong de prd: dois formatos

Projeto `contabilizei-prod-01`, `resource.labels.namespace_name="kong"`. Retenção de ~30 dias. O Kong de dev não manda log para o Cloud Logging.

**Armadilha:** em 2026-11-25 o log de acesso mudou de formato. Uma consulta que só lê um dos dois perde a outra parte da janela de 30 dias. Aconteceu no levantamento de consumidores do microsservico-agrupamento-guias: o JSON não mostrava o pico de 16 a 19/11 do retorno do ativo por `externalId`.

| Período | Formato | Filtro | Tem consumer? |
| --- | --- | --- | --- |
| até 2026-11-24 | `textPayload`: `\<data>-\<bytes>-\GET <path?query> HTTP/1.1-\<user agent>-\<status>-\<ip>-\<x-forwarded-for>` | `textPayload:"/<prefixo>/<rota>"` | não: atribuir pelo user agent e pelo IP de origem, comparando com o período em JSON |
| desde 2026-11-25 | `jsonPayload` com `consumer`, `method`, `uri`, `request` (com a query), `status`, `user_agent`, `remote_addr`, `upstream_host` | `jsonPayload.uri:"/<prefixo>/"` | sim (`jsonPayload.consumer`) |

```sh
# JSON (com consumer)
gcloud logging read 'resource.labels.namespace_name="kong" AND jsonPayload.uri:"/agrupamento-guias/" AND timestamp>="2026-11-25T00:00:00Z"' \
  --project contabilizei-prod-01 --format='json(jsonPayload.consumer,jsonPayload.method,jsonPayload.uri,jsonPayload.request,jsonPayload.status,jsonPayload.user_agent)' --limit 20000
# Texto (sem consumer)
gcloud logging read 'resource.labels.namespace_name="kong" AND textPayload:"/agrupamento-guias/notificacao/diagnostico"' \
  --project contabilizei-prod-01 --format='value(timestamp,textPayload)' --limit 5000
```

- Rotas com chamada mensal (ex: retorno do ativo do dia 15) concentram o tráfego em poucos dias: conferir a distribuição por dia antes de concluir que um parâmetro "nunca" é usado.
- Consultas largas no formato texto são lentas (vários minutos); restringir o filtro à rota.
