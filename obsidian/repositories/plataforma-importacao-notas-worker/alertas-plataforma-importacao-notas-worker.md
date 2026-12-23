---
name: alertas-plataforma-importacao-notas-worker
description: "Alertas do plataforma-importacao-notas-worker: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-importacao-notas-worker
repositorio: plataforma-importacao-notas-worker
atualizado_em: 2026-12-23
---

# Alertas de plataforma-importacao-notas-worker

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

28 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [importacao-notas-worker](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22importacao-notas-worker%22) | POC Centralizador | PC-NOTAS | 18 |
| [importacao-notas-worker-batch](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22importacao-notas-worker-batch%22) | POC Centralizador | PC-NOTAS | 6 |
| [process-importar-nfe](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-importar-nfe%22) | POC Centralizador | PC-NOTAS | 4 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
