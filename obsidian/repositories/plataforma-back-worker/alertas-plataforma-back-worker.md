---
name: alertas-plataforma-back-worker
description: "Alertas do plataforma-back-worker: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-back-worker
repositorio: plataforma-back-worker
atualizado_em: 2026-12-23
---

# Alertas de plataforma-back-worker

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [\[WARNING\] Taxa Erro 5xx — contabilizei-back-worker](https://grafana.ctbz.com.br/alerting/grafana/fg0fk31an44qob/view) | POC Centralizador | PC-NOTAS |
| [\[CRITICAL\] Taxa Erro 5xx — contabilizei-back-worker](https://grafana.ctbz.com.br/alerting/grafana/cg0fk31aults0d/view) | POC Centralizador | PC-NOTAS |
| [\[WARNING\] Heap (Media) — contabilizei-back-worker](https://grafana.ctbz.com.br/alerting/grafana/fg0fk31azlmgwd/view) | POC Centralizador | PC-NOTAS |
| [\[CRITICAL\] Heap (Media) — contabilizei-back-worker](https://grafana.ctbz.com.br/alerting/grafana/ag0fk31b73bi8b/view) | POC Centralizador | PC-NOTAS |
| [\[WARNING\] Taxa Erro 5xx — contabilizei-back-worker · /rest/worker/notificar/limiteNotasNotificacaoPorEmpresa](https://grafana.ctbz.com.br/alerting/grafana/ag0fk31bc3474d/view) | POC Centralizador | PC-NOTAS |
| [\[CRITICAL\] Taxa Erro 5xx — contabilizei-back-worker · /rest/worker/notificar/limiteNotasNotificacaoPorEmpresa](https://grafana.ctbz.com.br/alerting/grafana/fg0fk31bjkt8gc/view) | POC Centralizador | PC-NOTAS |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
