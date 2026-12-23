---
name: alertas-contabilizei-movimentacao-back
description: "Alertas do contabilizei-movimentacao-back: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contabilizei-movimentacao-back
repositorio: contabilizei-movimentacao-back
atualizado_em: 2026-12-23
---

# Alertas de contabilizei-movimentacao-back

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [contabilizei-movimentacao-back-exceptions](https://console.cloud.google.com/monitoring/alerting/policies/1423261065113603630?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |

## Grafana

73 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [contabilizei-movimentacao-back](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-movimentacao-back%22) | POC Centralizador | CONTABIL_ALTA_PRIORIDADE | 50 |
| [contabilizei-movimentacao-back-worker](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-movimentacao-back-worker%22) | POC Centralizador | CONTABIL_ALTA_PRIORIDADE | 15 |
| [process-escrituracao](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-escrituracao%22) | POC Centralizador | CONTABIL_ALTA_PRIORIDADE | 4 |
| [process-caixa-extrato](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-caixa-extrato%22) | POC Centralizador | CONTABIL_ALTA_PRIORIDADE | 4 |

## Uptime Kuma

- [Contábil - contabilizei-movimentacao-back](https://uptime-kuma.ctbz.com.br/dashboard): `api-gateway.ctbz.prd/movimentacao/rest/q/health` (fora das status pages do time; o link abre o painel geral)
