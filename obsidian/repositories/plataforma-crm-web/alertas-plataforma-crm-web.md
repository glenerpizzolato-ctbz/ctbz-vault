---
name: alertas-plataforma-crm-web
description: "Alertas do plataforma-crm-web: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - plataforma-crm-web
repositorio: plataforma-crm-web
atualizado_em: 2026-12-23
---

# Alertas de plataforma-crm-web

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [contabilizei-crm-web - Assinatura jira-inativacao-empresa-consultas - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/18234233568485612646?project=contabilizei-crm) | `contabilizei-crm` | ativo |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [Taxa de erros - Plataforma-crm-web](https://grafana.ctbz.com.br/alerting/grafana/bfewvnk9v5ybka/view) | Atendimento | CRM |
| [\[warning\] atendimento-zendesk: Atendimento Zendesk — Taxa de erro 5xx (crm-web)](https://grafana.ctbz.com.br/alerting/grafana/cfwkhxrvp5bswc/view) | POC Centralizador | PC-ATENDIMENTO |
| [\[critical\] atendimento-zendesk: Atendimento Zendesk — Taxa de erro 5xx (crm-web)](https://grafana.ctbz.com.br/alerting/grafana/afwkhxrvwn0u8d/view) | POC Centralizador | PC-ATENDIMENTO |
| [\[WARNING\] Latencia P95 — crm-web](https://grafana.ctbz.com.br/alerting/grafana/efmrz0iv8bqpsd/view) | Atendimento | CRM |
| [\[CRITICAL\] Latencia P95 — crm-web](https://grafana.ctbz.com.br/alerting/grafana/dfmrz0ivdbjeoc/view) | Atendimento | CRM |
| [\[WARNING\] Taxa Erro 5xx — crm-web](https://grafana.ctbz.com.br/alerting/grafana/ffmrz0ivdbjepe/view) | Atendimento | CRM |
| [\[CRITICAL\] Taxa Erro 5xx — crm-web](https://grafana.ctbz.com.br/alerting/grafana/cfmrz0ivftfr4b/view) | Atendimento | CRM |
| [\[WARNING\] Publish Errors (rate) — crm-web · alteracao_empresa](https://grafana.ctbz.com.br/alerting/grafana/cfmrz0ivibc3kb/view) | Atendimento | CRM |
| [\[CRITICAL\] Publish Errors (rate) — crm-web · alteracao_empresa](https://grafana.ctbz.com.br/alerting/grafana/efmrz0ivkt8g0d/view) | Atendimento | CRM |
| [\[WARNING\] Error Rate (%) — crm-web](https://grafana.ctbz.com.br/alerting/grafana/dfmrz0ivnb4sga/view) | Atendimento | CRM |
| [\[CRITICAL\] Error Rate (%) — crm-web](https://grafana.ctbz.com.br/alerting/grafana/cfmrz0ivsaxhcc/view) | Atendimento | CRM |
| [\[WARNING\] Taxa Erro 5xx — crm-web · Simular Plano Saude V2](https://grafana.ctbz.com.br/alerting/grafana/afmrz0ivusttse/view) | Atendimento | CRM |
| [\[CRITICAL\] Taxa Erro 5xx — crm-web · Simular Plano Saude V2](https://grafana.ctbz.com.br/alerting/grafana/efmrz0ivxaq68c/view) | Atendimento | CRM |
| [\[WARNING\] Lentidão sustentada — crm-web · Dados Basicos Empresa](https://grafana.ctbz.com.br/alerting/grafana/bfmrz0ivzsmiob/view) | Atendimento | CRM |
| [\[CRITICAL\] Lentidão sustentada — crm-web · Dados Basicos Empresa](https://grafana.ctbz.com.br/alerting/grafana/afmrz0iw2aiv4e/view) | Atendimento | CRM |
| [\[WARNING\] Latencia P95 — crm-web · Informe Rendimentos - Restricoes](https://grafana.ctbz.com.br/alerting/grafana/ffmrz0iw7abk0f/view) | Atendimento | CRM |
| [\[CRITICAL\] Latencia P95 — crm-web · Informe Rendimentos - Restricoes](https://grafana.ctbz.com.br/alerting/grafana/bfmrz0iw7abk1e/view) | Atendimento | CRM |
| [\[WARNING\] Taxa Erro 5xx — crm-web · Empresas - Inativar](https://grafana.ctbz.com.br/alerting/grafana/cfmrz0iw9s7wgc/view) | Atendimento | CRM |
| [\[CRITICAL\] Taxa Erro 5xx — crm-web · Empresas - Inativar](https://grafana.ctbz.com.br/alerting/grafana/bfmrz0iwca48wc/view) | Atendimento | CRM |
| [\[WARNING\] Lentidão prolongada — crm-web · Dados Basicos Empresa](https://grafana.ctbz.com.br/alerting/grafana/eg3a7glta330ge/view) | Atendimento | CRM |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

- [CRM - CRM Web](https://uptime-kuma.ctbz.com.br/dashboard): `api-gateway.ctbz.prd/crm-web/crm/rest/public/health` (fora das status pages do time; o link abre o painel geral)
