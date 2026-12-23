---
name: alertas-experts-contabil
description: "Alertas do experts-contabil: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - experts-contabil
repositorio: experts-contabil
atualizado_em: 2026-12-23
---

# Alertas de experts-contabil

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [\[CASHFLOW\] \[CONTABIL\] Transactions Endpoint  Latency](https://console.cloud.google.com/monitoring/alerting/policies/3319768994510549555?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo |
| [\[ANY ERROR\] \[CONTABIL\] experts-contabil errors](https://console.cloud.google.com/monitoring/alerting/policies/11004605721668012787?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | desligado |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
