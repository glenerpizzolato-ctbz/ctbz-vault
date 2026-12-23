---
name: alertas-email-service
description: "Alertas do email-service: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - email-service
repositorio: email-service
atualizado_em: 2026-12-23
---

# Alertas de email-service

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| email-service: envio parado por indisponibilidade do SMTP | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/email-service/-/blob/master/terraform/prd/monitoring.tf#L7) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/18088137523906670306?project=atendimento-canais-prd) |
| email-service: mensagem antiga não confirmada em subscription de trabalho | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/email-service/-/blob/master/terraform/prd/monitoring.tf#L67) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/11707524049960033343?project=atendimento-canais-prd) |
| email-service: mensagem em dead letter queue | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/email-service/-/blob/master/terraform/prd/monitoring.tf#L202) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/4034984615147915253?project=atendimento-canais-prd) |

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [Email Service - latencia p95 do SMTP alta](https://grafana.ctbz.com.br/alerting/grafana/cfy9kmfjiw8aoe/view) | Experts | EXPERTS |
| [Email Service - falha permanente de envio](https://grafana.ctbz.com.br/alerting/grafana/bfy9kmfj8wmwwb/view) | Experts | EXPERTS |
| [Jira 4XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/afp8qsv3ccy68c/view) | Experts | EXPERTS |
| [Jira 5XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/efp8qw2z0s7b4e/view) | Experts | EXPERTS |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |

## Uptime Kuma

- [Experts - Email Service](https://uptime-kuma.ctbz.com.br/dashboard/276): `api-gateway.ctbz.prd/email-service/healthz` (status page [`experts`](https://uptime-kuma.ctbz.com.br/status/experts))

## Relacionadas

- [[alertas-de-envio]]
