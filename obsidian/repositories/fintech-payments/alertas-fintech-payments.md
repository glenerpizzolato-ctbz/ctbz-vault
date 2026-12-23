---
name: alertas-fintech-payments
description: "Alertas do fintech-payments: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - fintech-payments
repositorio: fintech-payments
atualizado_em: 2026-12-23
---

# Alertas de fintech-payments

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

29 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [fintech-grupoc](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fintech-grupoc%22) | Fintech | Fintech - OpsGenie | 9 |
| [fintech-payments](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fintech-payments%22) | POC Centralizador | PC-FINTECH | 6 |
| [fintech-tier1](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fintech-tier1%22) | Fintech | Fintech - OpsGenie | 5 |
| [Fintech](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Fintech%22) | Fintech | (policy) | 3 |
| [fintech-rotas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fintech-rotas%22) | Fintech | Fintech - Google Chat | 2 |
| [Fintech](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Fintech%22) | Fintech | Fintech - OpsGenie | 2 |
| [fintech-criticos](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fintech-criticos%22) | Fintech | Fintech - Google Chat | 2 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

- [Fintech - Payments](https://uptime-kuma.ctbz.com.br/dashboard): `api-gateway.ctbz.prd/payments/actuator/health` (fora das status pages do time; o link abre o painel geral)
