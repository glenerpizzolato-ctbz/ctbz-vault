---
name: alertas-saude-empresa-pendencias
description: "Alertas do saude-empresa-pendencias: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - saude-empresa-pendencias
repositorio: saude-empresa-pendencias
atualizado_em: 2026-12-23
---

# Alertas de saude-empresa-pendencias

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — pendências: erros na análise geral](https://grafana.ctbz.com.br/alerting/grafana/ffwun4xzk1ekgb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — pendências: erros na análise geral](https://grafana.ctbz.com.br/alerting/grafana/ffwun4xzp179cd/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — pendências: latência P95 na análise geral](https://grafana.ctbz.com.br/alerting/grafana/cfwun4xzwiwaod/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — pendências: latência P95 na análise geral](https://grafana.ctbz.com.br/alerting/grafana/bfwun4y040lc0d/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — pendências: erros na tipificação](https://grafana.ctbz.com.br/alerting/grafana/afwun4y0biadcd/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — pendências: erros na tipificação](https://grafana.ctbz.com.br/alerting/grafana/efwun4y0izzeof/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — pendências: latência P95 na tipificação](https://grafana.ctbz.com.br/alerting/grafana/ffwun4y0nzs3kb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — pendências: latência P95 na tipificação](https://grafana.ctbz.com.br/alerting/grafana/bfwun4y0vhh4wb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — pendências: erros na resolução por CNPJ](https://grafana.ctbz.com.br/alerting/grafana/efwun4y24fncwb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — pendências: erros na resolução por CNPJ](https://grafana.ctbz.com.br/alerting/grafana/afwun4y29fg1sa/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — pendências: latência P95 na resolução por CNPJ](https://grafana.ctbz.com.br/alerting/grafana/bfwun4y2ef8qof/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — pendências: latência P95 na resolução por CNPJ](https://grafana.ctbz.com.br/alerting/grafana/bfwun4y2lwxs0f/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — Taxa de erro 5xx agregada](https://grafana.ctbz.com.br/alerting/grafana/bfwun4y2temtca/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — Taxa de erro 5xx agregada](https://grafana.ctbz.com.br/alerting/grafana/efwun4y30wbuof/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] sdc-saude-empresa: sdc-saude-empresa — Latência P95 agregada](https://grafana.ctbz.com.br/alerting/grafana/bfwun4y3avx8gb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] sdc-saude-empresa: sdc-saude-empresa — Latência P95 agregada](https://grafana.ctbz.com.br/alerting/grafana/efwun4y3fvpxcf/view) | POC Centralizador | PC-IMPOSTOS |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
