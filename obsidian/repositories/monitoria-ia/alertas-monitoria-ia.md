---
name: alertas-monitoria-ia
description: "Alertas do monitoria-ia: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - monitoria-ia
repositorio: monitoria-ia
atualizado_em: 2026-12-23
---

# Alertas de monitoria-ia

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [CloudTask Monitoria-IA-Executor - Fila Crescendo e Não Sendo Processada](https://grafana.ctbz.com.br/alerting/grafana/bfkors8i8w1kwc/view) | Atendimento | CRM |
| [\[WARNING\] Taxa de falha LLM por prompt — monitoria-ia](https://grafana.ctbz.com.br/alerting/grafana/afmgghbgw9x4wf/view) | Atendimento | CRM |
| [\[CRITICAL\] Taxa de falha LLM por prompt — monitoria-ia](https://grafana.ctbz.com.br/alerting/grafana/dfmgghbgyrthca/view) | Atendimento | CRM |
| [\[WARNING\] Proporção de schema_invalid por prompt — monitoria-ia](https://grafana.ctbz.com.br/alerting/grafana/bfmgghbh3rm68b/view) | Atendimento | CRM |
| [\[CRITICAL\] Reprocessamento órfão — monitoria-ia](https://grafana.ctbz.com.br/alerting/grafana/dfmgghbh69iioc/view) | Atendimento | CRM |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
