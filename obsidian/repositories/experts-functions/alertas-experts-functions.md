---
name: alertas-experts-functions
description: "Alertas do experts-functions: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - experts-functions
repositorio: experts-functions
atualizado_em: 2026-12-23
---

# Alertas de experts-functions

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| function-email-holerites: holerite na DLQ | [`terraform/prd/email_holerites_alerts.tf`](https://gitlab.com/ctbz/experts/backend/experts-functions/-/blob/master/terraform/prd/email_holerites_alerts.tf#L3) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/10277244199291878862?project=contabilizei-experts-prd) |
| function-email-holerites: folha parada na fila há mais de 30 min | [`terraform/prd/email_holerites_alerts.tf`](https://gitlab.com/ctbz/experts/backend/experts-functions/-/blob/master/terraform/prd/email_holerites_alerts.tf#L53) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/18387287343503990204?project=contabilizei-experts-prd) |
| functions de holerite: log ERROR | [`terraform/prd/holerites_functions_alerts.tf`](https://gitlab.com/ctbz/experts/backend/experts-functions/-/blob/master/terraform/prd/holerites_functions_alerts.tf#L10) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/5578884131602014367?project=contabilizei-experts-prd) |
| functions de holerite: taxa de 5xx acima de 10% | [`terraform/prd/holerites_functions_alerts.tf`](https://gitlab.com/ctbz/experts/backend/experts-functions/-/blob/master/terraform/prd/holerites_functions_alerts.tf#L69) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/9831304792932252880?project=contabilizei-experts-prd) |

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [All Cloud Run - Instance Count Mean](https://console.cloud.google.com/monitoring/alerting/policies/11778665304965880306?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | desligado |
| [All Cloud Run - Container CPU Utilization](https://console.cloud.google.com/monitoring/alerting/policies/13323870200035816420?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |
| [All Cloud Run - Container Memory Utilization](https://console.cloud.google.com/monitoring/alerting/policies/9993181124056228031?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [\[critical\] finalizacao-folha: Finalização Folha — Erros de publicação (dominio-folha-mensal-finalizada)](https://grafana.ctbz.com.br/alerting/grafana/ffwkhyx9elblsc/view) | POC Centralizador | PC-OBA |
| [\[warning\] finalizacao-folha: Finalização Folha — Erros de publicação (dominio-folha-mensal-finalizada)](https://grafana.ctbz.com.br/alerting/grafana/ffwkhyx99liwwe/view) | POC Centralizador | PC-OBA |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
