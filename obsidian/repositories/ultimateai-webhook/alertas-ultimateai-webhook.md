---
name: alertas-ultimateai-webhook
description: "Alertas do ultimateai-webhook: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - ultimateai-webhook
repositorio: ultimateai-webhook
atualizado_em: 2026-12-23
---

# Alertas de ultimateai-webhook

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
| [UltimateAI - Falha de integração backend por integração (≥10 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/dfzttzsaodipse/view) | Experts | EXPERTS |
| [UltimateAI - Falha de escalonamento para humano (≥3 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/bfzttzsatdbeoe/view) | Experts | EXPERTS |
| [UltimateAI - Technical error enviado no chat (≥10 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/cfzttzsb0v0g0e/view) | Experts | EXPERTS |
| [UltimateAI - Action Failed acima do normal (≥50 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/cfzttzsb8cphcc/view) | Experts | EXPERTS |
| [UltimateAI - Falha de integração backend por integração (≥10 em 5 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/afzuiti52ultsd/view) | Experts | ATENDIMENTO CANAIS |
| [UltimateAI - Falha de escalonamento para humano (≥3 em 5 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/ffzuiti57ueioa/view) | Experts | ATENDIMENTO CANAIS |
| [UltimateAI - Webhook respondendo erro (≥20 em 10 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/dfzuizzdajri8a/view) | Experts | EXPERTS |
| [UltimateAI - Webhook respondendo erro (≥20 em 10 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/efzuizzdfjk74d/view) | Experts | ATENDIMENTO CANAIS |
| [UltimateAI - Technical error enviado no chat (≥10 em 5 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/dfzuj16itedc0d/view) | Experts | ATENDIMENTO CANAIS |
| [UltimateAI: chamada ao webhook de IP fora do allowlist](https://grafana.ctbz.com.br/alerting/grafana/dfzuu1agg7myoc/view) | Experts | EXPERTS |
| [UltimateAI - Technical error em 3+ bots (≥2 em 5 min cada) • IP](https://grafana.ctbz.com.br/alerting/grafana/ag3t0pjywj3eof/view) | Experts | ATENDIMENTO CANAIS - V2 |
| [UltimateAI - Technical error em volume (soma dos bots ≥100 em 5 min) • IP](https://grafana.ctbz.com.br/alerting/grafana/dg3t0pjz1iw3kd/view) | Experts | ATENDIMENTO CANAIS - V2 |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
