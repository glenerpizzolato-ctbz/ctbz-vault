---
name: alertas-plataforma-fopag-worker
description: "Alertas do plataforma-fopag-worker: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-fopag-worker
repositorio: plataforma-fopag-worker
atualizado_em: 2026-12-23
---

# Alertas de plataforma-fopag-worker

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

40 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [fopag-worker](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22fopag-worker%22) | POC Centralizador | PC-OBA | 24 |
| [process-calculo-folha](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-calculo-folha%22) | POC Centralizador | PC-OBA | 4 |
| [process-entrega-esocial](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-entrega-esocial%22) | POC Centralizador | PC-OBA | 4 |
| [process-finalizacao-folha](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-finalizacao-folha%22) | POC Centralizador | PC-OBA | 4 |
| [process-folha-pagamento](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-folha-pagamento%22) | POC Centralizador | PC-OBA | 4 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
