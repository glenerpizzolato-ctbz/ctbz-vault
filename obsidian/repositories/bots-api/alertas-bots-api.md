---
name: alertas-bots-api
description: "Alertas do bots-api: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - bots-api
repositorio: bots-api
atualizado_em: 2026-12-23
---

# Alertas de bots-api

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| Encerramento com IA — falha definitiva na devolução | [`terraform/prd/monitoring.encerramento.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/bots-api/-/blob/master/terraform/prd/monitoring.encerramento.tf#L21) | ❌ não existe em prd |

O alerta só é criado se `crm_on_call_notification_channels` tiver um canal; o padrão é lista vazia, e ele não aparece no `contabilizei-prod-01`.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [Jira 4XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/afp8qsv3ccy68c/view) | Experts | EXPERTS |
| [Jira 5XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/efp8qw2z0s7b4e/view) | Experts | EXPERTS |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |
| [Ultimate AI - /telefone - 400 PARAMETRO_OBRIGATORIO](https://grafana.ctbz.com.br/alerting/grafana/efxuni0dkahogd/view) | Experts | EXPERTS |
| [Ultimate AI - /telefone - 404 CONTATO_NAO_ENCONTRADO](https://grafana.ctbz.com.br/alerting/grafana/bfxuni0dpaadcb/view) | Experts | EXPERTS |
| [Ultimate AI - /telefone - 500 ERRO_INTERNO](https://grafana.ctbz.com.br/alerting/grafana/dfxuni0dua328b/view) | Experts | EXPERTS |
| [Ultimate AI - /telefone - 502 FALHA_CONTATO_SERVICE](https://grafana.ctbz.com.br/alerting/grafana/dfxuni0e49og0c/view) | Experts | EXPERTS |
| [Ultimate AI - /telefone - 502 recorrente (contato-service)](https://grafana.ctbz.com.br/alerting/grafana/efxuni0e99h4we/view) | Experts | ATENDIMENTO CANAIS |
| [Ultimate AI - /telefone - sucesso (200)](https://grafana.ctbz.com.br/alerting/grafana/dfxuni0ee99tsa/view) | Experts | EXPERTS |

## Uptime Kuma

- [Experts - Bots API](https://uptime-kuma.ctbz.com.br/dashboard/275): `api-gateway.ctbz.prd/bots-api/healthz` (status page [`experts`](https://uptime-kuma.ctbz.com.br/status/experts))

## Relacionadas

- [[alerta-barrado-whatsapp]]
