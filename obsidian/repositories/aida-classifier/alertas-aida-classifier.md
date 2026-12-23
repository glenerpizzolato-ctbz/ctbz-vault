---
name: alertas-aida-classifier
description: "Alertas do aida-classifier: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - aida-classifier
repositorio: aida-classifier
atualizado_em: 2026-12-23
---

# Alertas de aida-classifier

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [\[aida-classifier-prd\] Alta taxa de erros de classificação](https://console.cloud.google.com/monitoring/alerting/policies/7374258644947457701?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-classifier-prd\] Erros de conexão com aida-back (metadados)](https://console.cloud.google.com/monitoring/alerting/policies/12644944677338759714?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-classifier-prd\] Instabilidade Vertex AI Re-ranking](https://console.cloud.google.com/monitoring/alerting/policies/4268282592161252619?project=aida-prd) | `aida-prd` | ativo |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
