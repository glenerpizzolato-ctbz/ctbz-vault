---
name: alertas-survey-service
description: "Alertas do survey-service: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - survey-service
repositorio: survey-service
atualizado_em: 2026-12-23
---

# Alertas de survey-service

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| survey-service: mensagem antiga sem ack em subscription de trabalho | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/survey-service/-/blob/master/terraform/prd/monitoring.tf#L24) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/8692584368903806758?project=atendimento-canais-prd) |
| survey-service: mensagem em dead letter queue | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/survey-service/-/blob/master/terraform/prd/monitoring.tf#L71) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/15140946592741101101?project=atendimento-canais-prd) |

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [CSAT • CSAT/FUP perdido (DLQ csat.window.dlq) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/eg4lam5nw8su8e/view) | Experts | ATENDIMENTO CANAIS |
| [CSAT • CSAT/FUP perdido (DLQ csat.window.dlq)](https://grafana.ctbz.com.br/alerting/grafana/eg4lam5nr905cf/view) | Experts | EXPERTS |
| [CSAT • Taxa de erro do ativo WhatsApp por source • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cg2lkpga8ouf4a/view) | Experts | ATENDIMENTO CANAIS |
| [CSAT • DLQ do callback whatsapp-ativo-status com mensagens](https://grafana.ctbz.com.br/alerting/grafana/dg2iy3hs4o16od/view) | Experts | EXPERTS |
| [CSAT • Taxa de erro do ativo WhatsApp por source](https://grafana.ctbz.com.br/alerting/grafana/cg2iy3hrzo8hsd/view) | Experts | EXPERTS |
| [Survey • Jobs do pg-boss com falha por fila](https://grafana.ctbz.com.br/alerting/grafana/eg44761kx5clcb/view) | Experts | EXPERTS |

## Uptime Kuma

Sem monitor ainda (2026-12-23). Alvo previsto: `api-gateway.ctbz.prd/survey-service/healthz`; rota e consumer no Kong em prd desde 2026-12-23 ([!798](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/798)). Falta o cadastro no Kuma: [[uptime-kuma-monitorar-servico]].
