---
name: alertas-contato-service
description: "Alertas do contato-service: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contato-service
repositorio: contato-service
atualizado_em: 2026-12-23
---

# Alertas de contato-service

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| contato-service: mensagem na DLQ do meta-webhooks-messages | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/contato-service/-/blob/master/terraform/prd/monitoring.tf#L7) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/9081699338303758922?project=atendimento-canais-prd) |

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [contato-service: Redis instável](https://console.cloud.google.com/monitoring/alerting/policies/2099328709270532244?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |
| [Ultimate AI - /telefone - 502 recorrente (contato-service)](https://grafana.ctbz.com.br/alerting/grafana/efxuni0e99h4we/view) | Experts | ATENDIMENTO CANAIS |

## Uptime Kuma

Sem monitor ainda (2026-12-23). Alvo previsto: `api-gateway.ctbz.prd/contato-service/healthz`; o consumer já existe no Kong. Falta o cadastro no Kuma: [[uptime-kuma-monitorar-servico]].
