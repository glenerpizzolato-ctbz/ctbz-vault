---
name: alertas-sentinela-atendimento
description: "Alertas do sentinela-atendimento: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - sentinela-atendimento
repositorio: sentinela-atendimento
atualizado_em: 2026-12-23
---

# Alertas de sentinela-atendimento

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [\[AIDA\] Cloud Run: taxa de 5xx > 20% por serviço](https://console.cloud.google.com/monitoring/alerting/policies/9133693232702887407?project=aida-prd) | `aida-prd` | ativo |
| [\[sentinela-atendimento-prd\] CRITICAL: Falhas ao enfileirar tasks no Cloud Tasks](https://console.cloud.google.com/monitoring/alerting/policies/6345874871381400979?project=aida-prd) | `aida-prd` | ativo |
| [\[sentinela-atendimento-prd\] CRITICAL: High Error Rate 5xx (>10%)](https://console.cloud.google.com/monitoring/alerting/policies/8562292466048848247?project=aida-prd) | `aida-prd` | ativo |
| [\[sentinela-atendimento-prd\] WARNING: Fallback LLM elevado (>10 em 5min)](https://console.cloud.google.com/monitoring/alerting/policies/141306463796287009?project=aida-prd) | `aida-prd` | ativo |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
