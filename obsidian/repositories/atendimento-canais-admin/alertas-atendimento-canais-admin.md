---
name: alertas-atendimento-canais-admin
description: "Alertas do atendimento-canais-admin: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - atendimento-canais-admin
repositorio: atendimento-canais-admin
atualizado_em: 2026-12-23
---

# Alertas de atendimento-canais-admin

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [Cloud Run % Errors](https://console.cloud.google.com/monitoring/alerting/policies/13256183203444533616?project=atendimento-canais-prd) | `atendimento-canais-prd` | ativo, vale para todo Cloud Run do projeto |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

- [Engenharia Canais - Atendimento Canais Admin](https://uptime-kuma.ctbz.com.br/dashboard): `api-gateway.ctbz.prd/atendimento-canais-admin/api/healthz` (fora das status pages do time; o link abre o painel geral)

## Relacionadas

- [[plano-uptime-kuma]]
