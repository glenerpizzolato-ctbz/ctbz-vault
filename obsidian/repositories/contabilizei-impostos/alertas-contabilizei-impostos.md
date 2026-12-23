---
name: alertas-contabilizei-impostos
description: "Alertas do contabilizei-impostos: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contabilizei-impostos
repositorio: contabilizei-impostos
atualizado_em: 2026-12-23
---

# Alertas de contabilizei-impostos

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

130 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [process-fator-r](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-fator-r%22) | POC Centralizador | PC-IMPOSTOS | 30 |
| [contabilizei-impostos](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-impostos%22) | POC Centralizador | PC-IMPOSTOS | 21 |
| [microservico-guia-darf-inss](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22microservico-guia-darf-inss%22) | POC Centralizador | PC-IMPOSTOS | 20 |
| [process-geracao-darf-lp](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-geracao-darf-lp%22) | POC Centralizador | PC-IMPOSTOS | 18 |
| [process-darf-unificada](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-darf-unificada%22) | POC Centralizador | PC-IMPOSTOS | 16 |
| [contabilizei-robos](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22contabilizei-robos%22) | POC Centralizador | PC-IMPOSTOS | 11 |
| [process-geracao-iss-lp](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-geracao-iss-lp%22) | POC Centralizador | PC-IMPOSTOS | 4 |
| [process-recalculo-guias](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-recalculo-guias%22) | POC Centralizador | PC-IMPOSTOS | 4 |
| [gestao-creditos-ibs-cbs](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22gestao-creditos-ibs-cbs%22) | POC Centralizador | Reforma Tributaria - health | 2 |
| [apurador-ibs-cbs](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22apurador-ibs-cbs%22) | POC Centralizador | Reforma Tributaria - health | 2 |
| [cloud-funtions-alerts](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22cloud-funtions-alerts%22) | Impostos | (policy) | 1 |
| [Cloud Tasks](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Cloud%20Tasks%22) | Alertas | (policy) | 1 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
