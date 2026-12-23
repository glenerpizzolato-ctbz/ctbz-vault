---
name: alertas-ticketing-service
description: "Alertas do ticketing-service: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - ticketing-service
repositorio: ticketing-service
atualizado_em: 2026-12-23
---

# Alertas de ticketing-service

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [Ticketing Service • Jira API Rate limit](https://grafana.ctbz.com.br/alerting/grafana/aej3vvwmo35s0d/view) | Experts | EXPERTS |

## Uptime Kuma

- [Experts - Ticketing Service](https://uptime-kuma.ctbz.com.br/dashboard/272): `api-gateway.ctbz.prd/ticketing-service/healthz` (status page [`experts`](https://uptime-kuma.ctbz.com.br/status/experts))
