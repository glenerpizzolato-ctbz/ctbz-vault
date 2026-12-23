---
name: alertas-contabilizei-agents
description: "Alertas do contabilizei-agents: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contabilizei-agents
repositorio: contabilizei-agents
atualizado_em: 2026-12-23
---

# Alertas de contabilizei-agents

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [Experts • contabilizei-agents • 503 Unavailable](https://console.cloud.google.com/monitoring/alerting/policies/13871559950438368468?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [Experts • contabilizei-agents • Indisponibilidade Agent](https://console.cloud.google.com/monitoring/alerting/policies/6710268852480586609?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [Experts • contabilizei-agents • Indisponibilidade BD](https://console.cloud.google.com/monitoring/alerting/policies/13855905382543163245?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [Experts • contabilizei-agents • Taxa de Erros Elevada](https://console.cloud.google.com/monitoring/alerting/policies/10605139234853393750?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [Jira 4XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/afp8qsv3ccy68c/view) | Experts | EXPERTS |
| [Jira 5XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/efp8qw2z0s7b4e/view) | Experts | EXPERTS |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |
| [Agents • Latência Média de Resposta](https://grafana.ctbz.com.br/alerting/grafana/dfd5cn9yhb0g0f/view) | Experts | EXPERTS |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].

## Atenção

Não há container com esse nome no GKE de prd (conferido em 2026-12-23): os alertas podem estar sobrando.
