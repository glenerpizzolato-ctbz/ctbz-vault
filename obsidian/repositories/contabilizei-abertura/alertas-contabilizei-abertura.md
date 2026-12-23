---
name: alertas-contabilizei-abertura
description: "Alertas do contabilizei-abertura: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contabilizei-abertura
repositorio: contabilizei-abertura
atualizado_em: 2026-12-23
---

# Alertas de contabilizei-abertura

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

25 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [abertura](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22abertura%22) | POC Centralizador | PC-ONBOARDING | 12 |
| [classificador-fiscal-cnae](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22classificador-fiscal-cnae%22) | POC Centralizador | PC-ONBOARDING | 4 |
| [contabilizei-elegibilidade-beneficio-fiscal](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-elegibilidade-beneficio-fiscal%22) | POC Centralizador | PC-ONBOARDING | 4 |
| [fintech-rotas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fintech-rotas%22) | Fintech | Fintech - Google Chat | 2 |
| [Fintech](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Fintech%22) | Fintech | Fintech - Google Chat | 1 |
| [Fintech](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Fintech%22) | Fintech | Fintech - OpsGenie | 1 |
| [Cloud Tasks](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Cloud%20Tasks%22) | Alertas | (policy) | 1 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

- [Onboarding e Retenção - contabilizei-abertura](https://uptime-kuma.ctbz.com.br/dashboard): `api-gateway.ctbz.prd/abertura/rest/public/health` (fora das status pages do time; o link abre o painel geral)
