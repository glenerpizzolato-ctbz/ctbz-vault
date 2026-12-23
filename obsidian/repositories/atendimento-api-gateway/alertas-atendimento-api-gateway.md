---
name: alertas-atendimento-api-gateway
description: "Alertas do atendimento-api-gateway: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - atendimento-api-gateway
repositorio: atendimento-api-gateway
atualizado_em: 2026-12-23
---

# Alertas de atendimento-api-gateway

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [atendimento-api-gateway-erro](https://console.cloud.google.com/monitoring/alerting/policies/13773282757676717251?project=contabilizei-crm) | `contabilizei-crm` | ativo |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

- [CRM - Atendimento](https://uptime-kuma.ctbz.com.br/dashboard/108): `atendimento.ctbz.com.br/gateway/health/status/ready` (status page [`canais`](https://uptime-kuma.ctbz.com.br/status/canais))

Testa o status do próprio Kong, não dos serviços atrás dele ([[uptime-kuma-monitorar-servico]]).
