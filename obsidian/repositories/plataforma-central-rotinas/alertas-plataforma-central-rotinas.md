---
name: alertas-plataforma-central-rotinas
description: "Alertas do plataforma-central-rotinas: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-central-rotinas
repositorio: plataforma-central-rotinas
atualizado_em: 2026-12-23
---

# Alertas de plataforma-central-rotinas

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [\[WARNING\] Latencia P95 — plataforma-central-rotinas · /central-rotinas/auth/todas-pendencias-e-rotinas/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/bg4p3sbfid3b4c/view) | POC Centralizador | PC-CANAIS-XP |
| [\[CRITICAL\] Latencia P95 — plataforma-central-rotinas · /central-rotinas/auth/todas-pendencias-e-rotinas/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/dg4p3sbfuul1cb/view) | POC Centralizador | PC-CANAIS-XP |
| [\[WARNING\] Taxa Erro 5xx — plataforma-central-rotinas · /central-rotinas/auth/todas-pendencias-e-rotinas/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/dg4p3sbg4u6f4b/view) | POC Centralizador | PC-CANAIS-XP |
| [\[CRITICAL\] Taxa Erro 5xx — plataforma-central-rotinas · /central-rotinas/auth/todas-pendencias-e-rotinas/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/bg4p3sbgcbvggc/view) | POC Centralizador | PC-CANAIS-XP |
| [\[WARNING\] Latencia P95 — plataforma-central-rotinas · /central-rotinas/auth/pendencias-dados-acesso-impostos/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/dg4p3sbghbo5cd/view) | POC Centralizador | PC-CANAIS-XP |
| [\[CRITICAL\] Latencia P95 — plataforma-central-rotinas · /central-rotinas/auth/pendencias-dados-acesso-impostos/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/dg4p3sbgmbgu8a/view) | POC Centralizador | PC-CANAIS-XP |
| [\[WARNING\] Taxa Erro 5xx — plataforma-central-rotinas · /central-rotinas/auth/pendencias-dados-acesso-impostos/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/cg4p3sbgrb9j4a/view) | POC Centralizador | PC-CANAIS-XP |
| [\[CRITICAL\] Taxa Erro 5xx — plataforma-central-rotinas · /central-rotinas/auth/pendencias-dados-acesso-impostos/{cnpj}](https://grafana.ctbz.com.br/alerting/grafana/dg4p3sbgwb280a/view) | POC Centralizador | PC-CANAIS-XP |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
