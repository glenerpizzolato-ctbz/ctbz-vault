---
name: alertas-meta-webhooks
description: "Alertas do meta-webhooks: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - meta-webhooks
repositorio: meta-webhooks
atualizado_em: 2026-12-23
---

# Alertas de meta-webhooks

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| meta-webhooks: arquivo bruto parado na subscription para o GCS | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/meta-webhooks/-/blob/master/terraform/prd/monitoring.tf#L12) | ❓ não verificado (sem acesso a `ctbz-meta-prd`) |
| meta-webhooks: falha ao publicar no Pub/Sub | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/meta-webhooks/-/blob/master/terraform/prd/monitoring.tf#L68) | ❓ não verificado (sem acesso a `ctbz-meta-prd`) |
| meta-webhooks: rejeições acima do patamar (gatilho do upgrade da ADR-004) | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/atendimento-canais/meta-webhooks/-/blob/master/terraform/prd/monitoring.tf#L111) | ❓ não verificado (sem acesso a `ctbz-meta-prd`) |

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor ainda (2026-12-23). Alvo previsto: `api-gateway.ctbz.prd/meta-webhooks/livez`; rota e consumer no Kong em prd desde 2026-12-23 ([!800](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/800)); sem código no serviço, a `/livez` já vem do zezu-core. Falta o cadastro no Kuma: [[uptime-kuma-monitorar-servico]].
