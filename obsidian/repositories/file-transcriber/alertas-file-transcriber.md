---
name: alertas-file-transcriber
description: "Alertas do file-transcriber: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - file-transcriber
repositorio: file-transcriber
atualizado_em: 2026-12-23
---

# Alertas de file-transcriber

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [\[AIDA\] Cloud Run: taxa de 5xx > 20% por serviço](https://console.cloud.google.com/monitoring/alerting/policies/9133693232702887407?project=aida-prd) | `aida-prd` | ativo |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
