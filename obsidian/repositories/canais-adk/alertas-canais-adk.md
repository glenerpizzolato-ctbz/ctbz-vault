---
name: alertas-canais-adk
description: "Alertas do canais-adk: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - canais-adk
repositorio: canais-adk
atualizado_em: 2026-12-23
---

# Alertas de canais-adk

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [Cloud Run % Errors](https://console.cloud.google.com/monitoring/alerting/policies/13256183203444533616?project=atendimento-canais-prd) | `atendimento-canais-prd` | ativo, vale para todo Cloud Run do projeto |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [canais-adk - Taxa de erro > 20% em 5 min (mín. 10 erros) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/cg85bpwqezfnkc/view) | Experts | EXPERTS |
| [Jira 4XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/afp8qsv3ccy68c/view) | Experts | EXPERTS |
| [Jira 5XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/efp8qw2z0s7b4e/view) | Experts | EXPERTS |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
