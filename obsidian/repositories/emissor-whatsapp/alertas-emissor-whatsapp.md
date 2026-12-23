---
name: alertas-emissor-whatsapp
description: "Alertas do emissor-whatsapp: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - emissor-whatsapp
repositorio: emissor-whatsapp
atualizado_em: 2026-12-23
---

# Alertas de emissor-whatsapp

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [All Cloud Run - Request Latency Mean](https://console.cloud.google.com/monitoring/alerting/policies/13838642337511814921?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | desligado |
| [EMISSOR individual - ERRORS](https://console.cloud.google.com/monitoring/alerting/policies/10481571474207361615?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | desligado |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
