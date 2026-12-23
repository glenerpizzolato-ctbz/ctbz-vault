---
name: alertas-experts-nfs
description: "Alertas do experts-nfs: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - experts-nfs
repositorio: experts-nfs
atualizado_em: 2026-12-23
---

# Alertas de experts-nfs

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

| Alerta | Arquivo | Em prd |
| --- | --- | --- |
| \[NFS\] Node abortou por estouro de heap do V8 | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/blob/master/terraform/prd/monitoring.tf#L35) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/128029675043487152?project=contabilizei-experts-prd) |
| \[NFS\] Utilização de memória do container acima de 80% | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/blob/master/terraform/prd/monitoring.tf#L101) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/10395259901466079398?project=contabilizei-experts-prd) |
| \[NFS\] Mensagem do Pub/Sub foi para a dead-letter | [`terraform/prd/monitoring.tf`](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/blob/master/terraform/prd/monitoring.tf#L152) | [ativo](https://console.cloud.google.com/monitoring/alerting/policies/4584513136051758339?project=contabilizei-experts-prd) |

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [Burn rate on 90% - Disponibilidade - Dia no calendário](https://console.cloud.google.com/monitoring/alerting/policies/18130286427747871436?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo |
| [\[NFS\] \[INELEGIVEL\] Jira NFs inelegivel preso com status 400](https://console.cloud.google.com/monitoring/alerting/policies/11067026189438323219?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo |
| [\[ANY ERROR\] \[NFS\] experts-nfs errors](https://console.cloud.google.com/monitoring/alerting/policies/15539196530617786867?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | desligado |
| [experts_nfs - ERRORS COUNT](https://console.cloud.google.com/monitoring/alerting/policies/1593117452070550533?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | desligado |
| [All Cloud Run - Container CPU Utilization](https://console.cloud.google.com/monitoring/alerting/policies/13323870200035816420?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |
| [All Cloud Run - Container Memory Utilization](https://console.cloud.google.com/monitoring/alerting/policies/9993181124056228031?project=contabilizei-experts-prd) | `contabilizei-experts-prd` | ativo, vale para todo Cloud Run do projeto |

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [experts-nfs - Sem tráfego em horário comercial (< 10 req em 10 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/cg85bpwqchjb4d/view) | Experts | EXPERTS |
| [Jira 4XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/afp8qsv3ccy68c/view) | Experts | EXPERTS |
| [Jira 5XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/efp8qw2z0s7b4e/view) | Experts | EXPERTS |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |
| [experts-nfs - Taxa de 5xx > 2% em 5 min (mín. 30 5xx) • IP](https://grafana.ctbz.com.br/alerting/grafana/bg7nusfuyae4ga/view) | Experts | ATENDIMENTO CANAIS - V2 |
| [experts-nfs - Taxa de 5xx > 2% em 5 min (mín. 30 5xx) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg7nv3mibk6bkc/view) | Experts | EXPERTS |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
