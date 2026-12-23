---
name: alertas-plataforma-faturamento-worker
description: "Alertas do plataforma-faturamento-worker: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-faturamento-worker
repositorio: plataforma-faturamento-worker
atualizado_em: 2026-12-23
---

# Alertas de plataforma-faturamento-worker

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

61 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [process-transmissao-das](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-transmissao-das%22) | POC Centralizador | PC-IMPOSTOS | 24 |
| [process-transmissao-pgdas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-transmissao-pgdas%22) | POC Centralizador | PC-IMPOSTOS | 20 |
| [process-geracao-darf-lp](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-geracao-darf-lp%22) | POC Centralizador | PC-IMPOSTOS | 12 |
| [process-fator-r](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-fator-r%22) | POC Centralizador | PC-IMPOSTOS | 4 |
| [faturamento-worker](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22faturamento-worker%22) | POC Centralizador | PC-IMPOSTOS | 1 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
