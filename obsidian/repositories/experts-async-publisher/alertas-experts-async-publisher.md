---
name: alertas-experts-async-publisher
description: "Alertas do experts-async-publisher: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - experts-async-publisher
repositorio: experts-async-publisher
atualizado_em: 2026-12-23
---

# Alertas de experts-async-publisher

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [All Cloud Run - Container CPU Utilization](https://console.cloud.google.com/monitoring/alerting/policies/13323870200035816420?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |
| [All Cloud Run - Container Memory Utilization](https://console.cloud.google.com/monitoring/alerting/policies/9993181124056228031?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [experts-async-publisher - Taxa de erro > 50% em 15 min (mín. 5 erros) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/dg85bpwqjz8cgf/view) | Experts | EXPERTS |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].

## Por que importa

Está no caminho do CSAT: Zendesk → `experts-api-gateway` → `experts-async-publisher` → Pub/Sub (`zendesk-trigger.p2p.csat-survey`) → `survey-service`. Se cair, o pedido de pesquisa nem chega à fila, e nenhum alerta de DLQ percebe.
