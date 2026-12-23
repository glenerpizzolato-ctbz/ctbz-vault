---
name: alertas-plataforma-web
description: "Alertas do plataforma-web: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-web
repositorio: plataforma-web
atualizado_em: 2026-12-23
---

# Alertas de plataforma-web

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

72 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [plataforma-web](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22plataforma-web%22) | POC Centralizador | PC-ENGAJAMENTO | 30 |
| [process-engajamento-notas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-engajamento-notas%22) | POC Centralizador | PC-ENGAJAMENTO | 8 |
| [process-cross-sell-multibeneficios](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-cross-sell-multibeneficios%22) | POC Centralizador | PC-CROSS-SELL | 8 |
| [Novo Emissor V2](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Novo%20Emissor%20V2%22) | Notas | ENGAJAMENTO | 5 |
| [Novo Emissor V2](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Novo%20Emissor%20V2%22) | Notas | ENGAJAMENTO Opsgenie | 5 |
| [process-recalculo-guias](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-recalculo-guias%22) | POC Centralizador | PC-IMPOSTOS | 4 |
| [process-engajamento-impostos](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-engajamento-impostos%22) | POC Centralizador | PC-ENGAJAMENTO | 4 |
| [process-engajamento-parcelamento](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-engajamento-parcelamento%22) | POC Centralizador | PC-ENGAJAMENTO | 2 |
| [Novo Emissor V2](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Novo%20Emissor%20V2%22) | Notas | ENGAJAMENTO - TEST | 2 |
| [process-engajamento-conciliacao](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-engajamento-conciliacao%22) | POC Centralizador | PC-ENGAJAMENTO | 2 |
| [Engajamento Notas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Engajamento%20Notas%22) | POC Centralizador | ENGAJAMENTO | 1 |
| [Engajamento Impostos](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Engajamento%20Impostos%22) | Impostos | ENGAJAMENTO - TEST | 1 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
