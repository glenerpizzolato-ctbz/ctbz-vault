---
name: alertas-emissor-whatsapp-reports
description: "Alertas do emissor-whatsapp-reports: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - emissor-whatsapp-reports
repositorio: emissor-whatsapp-reports
atualizado_em: 2026-12-23
---

# Alertas de emissor-whatsapp-reports

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [All Cloud Run - Container CPU Utilization](https://console.cloud.google.com/monitoring/alerting/policies/13323870200035816420?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |
| [All Cloud Run - Container Memory Utilization](https://console.cloud.google.com/monitoring/alerting/policies/9993181124056228031?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
