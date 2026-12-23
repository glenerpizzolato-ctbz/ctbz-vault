---
name: alertas-contabilizei-crm-webhooks
description: "Alertas do contabilizei-crm-webhooks: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contabilizei-crm-webhooks
repositorio: contabilizei-crm-webhooks
atualizado_em: 2026-12-23
---

# Alertas de contabilizei-crm-webhooks

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [contabilizei-crm-webhooks-erro](https://console.cloud.google.com/monitoring/alerting/policies/16145965723261075629?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [crm-webhooks -  erros na aplicação contabilizei-crm-webhooks](https://console.cloud.google.com/monitoring/alerting/policies/18002570694170667456?project=contabilizei-crm) | `contabilizei-crm` | ativo |

## Grafana

21 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [contabilizei-crm-webhooks](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-crm-webhooks%22) | Atendimento | CRM | 17 |
| [contabilizei-crm-webhooks](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-crm-webhooks%22) | POC Centralizador | PC-ATENDIMENTO | 4 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
