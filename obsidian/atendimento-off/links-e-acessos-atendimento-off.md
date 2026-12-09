---
name: links-e-acessos-atendimento-off
description: "Links do Atendimento OFF: repositórios (contador-inteligente-off, inbound-outbound-ai, aida-*), docs, planilhas, canal de alertas, painéis do Cloud Monitoring, Cloud Run, tópicos/assinaturas Pub/Sub, filas Cloud Tasks, Firestore, bucket, BigQuery e acessos necessários"
metadata:
  type: reference
tags:
  - atendimento-off
  - contador-inteligente-off
  - inbound-outbound-ai
atualizado_em: 2026-12-09
---

# Links e acessos do Atendimento OFF

Fonte: artefato [[atendimento-off-contabilizei]] (09/12/2026). Console = `https://console.cloud.google.com/...?project=aida-prd`.

## Repositórios (GitLab `ctbz/inteligencia-artificial`)

- [contador-inteligente-off](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/contador-inteligente-off) — núcleo do OFF
- [inbound-outbound-ai](https://gitlab.com/ctbz/inteligencia-artificial/geral/inbound-outbound-ai) — IO: entrada e saída do Zendesk
- [aida-back](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/aida-back) — Jarvis, temas, base de conhecimento
- [aida-front](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/aida-front) — painel AIDA (telas Atendimento Offline, Avaliação Publicável, importação de tickets)
- [aida-analytics](https://gitlab.com/ctbz/inteligencia-artificial/aida-analytics) — contexto de dados e relatórios
- [atendimento-zendesk](https://gitlab.com/ctbz/atendimento/geral/atendimento-zendesk) — grava no Zendesk (outro time)

## Documentação (no código)

- [Mapa do ecossistema](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/contador-inteligente-off/-/blob/master/docs/mapa-ecossistema.md) — referência viva (fluxo, contratos, tags, flags, com arquivo e linha)
- [Filtros do ticket](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/contador-inteligente-off/-/blob/master/docs/filtros-processamento-ticket.md)
- [Visibilidade da resposta](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/contador-inteligente-off/-/blob/master/docs/visibilidade-resposta.md)
- [AGENTS.md do OFF](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/contador-inteligente-off/-/blob/master/AGENTS.md)
- [Integração com o aida-back](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/aida-back/-/blob/master/docs/integracao-canal-off.md)
- [Gatilhos de ação do Zendesk](https://gitlab.com/ctbz/inteligencia-artificial/geral/inbound-outbound-ai/-/blob/master/docs/zendesk/gatilhos-de-acao.md)
- [Catálogo de alertas](https://gitlab.com/ctbz/inteligencia-artificial/atendimento/contador-inteligente-off/-/blob/master/docs/alertas-off-io.md)

## Acompanhamento

- [Planilha Acompanhamento OFF](https://docs.google.com/spreadsheets/d/1x1dpA6YYYFyRpAex_g8r7p0Skod39-ZZyu6yzlCIlog) — roadmap, correções e histórico
- [Planilha Mensagens OFF](https://docs.google.com/spreadsheets/d/19QZS4U9r6bVyk5HZ7A6fjbTlXPC9WfWDA2Fm4EFE9M0) — indicadores do BigQuery
- [Canal de alertas](https://chat.google.com/room/AAQA4XRs2wo) — "AIDA OFF e IO · Alertas de Produção"
- Painéis (Cloud Monitoring): [visão geral do OFF](https://console.cloud.google.com/monitoring/dashboards/builder/1acb8b41-9722-40e6-98aa-d566152fcedb?project=aida-prd), [visão geral do IO](https://console.cloud.google.com/monitoring/dashboards/builder/786df442-7fb8-4e14-9d1e-92797d2cb035?project=aida-prd), [alertas do OFF](https://console.cloud.google.com/monitoring/dashboards/builder/1da9ff17-4c5f-4122-b1b4-2c2f9f31b23a?project=aida-prd), [políticas de alerta](https://console.cloud.google.com/monitoring/alerting/policies?project=aida-prd)

## Infra GCP (`aida-prd`)

- Cloud Run (us-central1): `contador-inteligente-off-prd`, `inbound-outbound-ai-prd`, `aida-back-prd`
- Pub/Sub: `inbound-outbound-ai-comment-events` (IO → OFF mensagens), `inbound-outbound-ai-ticket-updates` (IO → OFF mudanças), `inbound-outbound-ai-csat-events` (IO → OFF CSAT), `inbound-outbound-ai-aida-responses` (OFF → IO), `atendimento-zendesk-atualizar-ticket` (projeto `contabilizei-crm`, IO → atendimento-zendesk), assinatura `contador-inteligente-off-recusas-zendesk-sub` (recusas → OFF); há assinaturas de DLQ
- Cloud Tasks: `contador-inteligente-off-prepare` (filtros, 1 tentativa), `contador-inteligente-off-process` (resposta, até 4), `inbound-outbound-event-aggregation` (IO: importação e reprocessamento)
- Firestore: databases `contador-inteligente-off` (auditoria e controle do ticket) e `inbound-outbound-ai` (tickets, comentários, contextos)
- Bucket de anexos: `aida-files-prd`
- BigQuery: `contabilizei-data.aida_prd_trusted.mensagens_off`
- Logs: `https://console.cloud.google.com/logs/query?project=aida-prd`

## Acessos a pedir

| Onde | Para quê |
| --- | --- |
| GitLab `ctbz/inteligencia-artificial` | código de IO, OFF, aida-back, aida-front, aida-analytics |
| GCP `aida-prd` e `aida-stg` | logs, Pub/Sub, Cloud Tasks, Firestore, Cloud Run, alertas |
| GCP `contabilizei-crm` | tópicos de webhook do Zendesk e de gravação |
| BigQuery `contabilizei-data` | `aida_prd_trusted.mensagens_off` |
| Zendesk | tickets, grupos, gatilhos, automações |
| ConfigCat | flags e regras de rollout (config "Atendimento OFF") |
| Painel AIDA (aida-front) | Atendimento Offline, Avaliação Publicável, importação |
| Google Chat e planilhas | canal de alertas, Acompanhamento OFF, Mensagens OFF |

Escrita em produção só combinada com o time.

Relacionadas: [[ecossistema-atendimento-off]], [[atendimento-off-contabilizei]].
