---
name: alertas-atendimento-zendesk
description: "Alertas do atendimento-zendesk: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - atendimento-zendesk
repositorio: atendimento-zendesk
atualizado_em: 2026-12-23
---

# Alertas de atendimento-zendesk

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [ATENDIMENTO ZENDESK \| Atendimento em grupo Em Espera por 10 minutos ou mais](https://console.cloud.google.com/monitoring/alerting/policies/16651051877244538465?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [ATENDIMENTO ZENDESK \| Atendimento em grupo de desconexão por 10 minutos ou mais](https://console.cloud.google.com/monitoring/alerting/policies/8956738159566743329?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [ATENDIMENTO ZENDESK \| Erro na atualização de atendimento em desconexão](https://console.cloud.google.com/monitoring/alerting/policies/3009330207892578015?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [ATENDIMENTO ZENDESK \| Erro na atualização de atendimento em encerramento automático](https://console.cloud.google.com/monitoring/alerting/policies/1510828449687671026?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Classificacao Automatica - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/18165333834691613661?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Conversar para Desconexao - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/6774676760223547700?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Encerramento Automatico - +100 Msgs](https://console.cloud.google.com/monitoring/alerting/policies/14452101701270654288?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Encerramento Automatico - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/13679840073860386066?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Replicacao de Tickets - +100 Msgs](https://console.cloud.google.com/monitoring/alerting/policies/5387645029691481416?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Replicacao de Tickets - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/5277104865784773916?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Replicação dos Tickets para Desconexao - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/7755921210497744797?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Replicação para o Firebase - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/14939484231072993311?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Retorno da Desconexao - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/2619896171042767285?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Assinatura de Tickets de Encerramento Por IA - Msg > 10 min](https://console.cloud.google.com/monitoring/alerting/policies/18419000015538226692?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Cliente recebeu mensagem de erro no Bot](https://console.cloud.google.com/monitoring/alerting/policies/6256234466803499166?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Cloud Task de agendamento de ativo (janela de envio) com tentativa falhando](https://console.cloud.google.com/monitoring/alerting/policies/1005434058223961599?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Dead Letter de eventos de atribuição contém mensagens](https://console.cloud.google.com/monitoring/alerting/policies/11953698866543899339?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Erros nas APIs do Bot da Zendesk](https://console.cloud.google.com/monitoring/alerting/policies/8047626019114217837?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Erros nas APIs dos Apps da Zendesk](https://console.cloud.google.com/monitoring/alerting/policies/6096898503644810779?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Erros nas Functions do Bot da Zendesk](https://console.cloud.google.com/monitoring/alerting/policies/14622429691708034802?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Erros no Worker Default](https://console.cloud.google.com/monitoring/alerting/policies/8719264530616448461?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Erros no Worker de Classificacao de Atendimento](https://console.cloud.google.com/monitoring/alerting/policies/16430370814538018680?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Erros no Worker de Desconexao](https://console.cloud.google.com/monitoring/alerting/policies/12001038693542947252?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Erros no Worker de Encerramento Automatico](https://console.cloud.google.com/monitoring/alerting/policies/1218639715683465390?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Erros no Worker de Webhooks](https://console.cloud.google.com/monitoring/alerting/policies/5078100530746049238?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Erros no Worker de WhatsApp Ativo](https://console.cloud.google.com/monitoring/alerting/policies/1402145658720797885?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Latência > 50s nas APIs dos Apps da Zendesk](https://console.cloud.google.com/monitoring/alerting/policies/17779327828588504750?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Latência > 8s nas APIs do Bot da Zendesk](https://console.cloud.google.com/monitoring/alerting/policies/6977598809614354396?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Latência > 8s nas Functions do Bot da Zendesk](https://console.cloud.google.com/monitoring/alerting/policies/16213197589977158946?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk - Merge de usuários bloqueado por ambiguidade](https://console.cloud.google.com/monitoring/alerting/policies/16987954078155625437?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Ticket de CanaOn em grupo de CanalOff](https://console.cloud.google.com/monitoring/alerting/policies/3263758039408636133?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |
| [atendimento-zendesk - Uso de CPU do Banco de Dados](https://console.cloud.google.com/monitoring/alerting/policies/17150251002601510050?project=contabilizei-crm) | `contabilizei-crm` | ativo |
| [atendimento-zendesk-web: erro 500 em tel-internacional/find](https://console.cloud.google.com/monitoring/alerting/policies/15633611163760380577?project=contabilizei-prod-01) | `contabilizei-prod-01` | ativo |

## Grafana

166 regras que citam o serviço, por grupo:

| Grupo | Pasta | Destino | Regras |
| --- | --- | --- | --- |
| [atendimento-zendesk-worker-desconexao](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-desconexao%22) | POC Centralizador | CRM | 74 |
| [atendimento-zendesk-web](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-web%22) | POC Centralizador | CRM | 16 |
| [atendimento-zendesk-worker-encerramento-automatico](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-encerramento-automatico%22) | POC Centralizador | CRM | 14 |
| [atendimento-zendesk-worker-dashboard-metricas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-dashboard-metricas%22) | POC Centralizador | CRM | 10 |
| [atendimento-zendesk-worker-painel-sync](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-painel-sync%22) | POC Centralizador | CRM | 9 |
| [atendimento-zendesk-worker-default](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-default%22) | POC Centralizador | CRM | 8 |
| [atendimento-zendesk-worker-webhooks](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-webhooks%22) | POC Centralizador | CRM | 8 |
| [atendimento-zendesk-worker-tickets-eventos](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-tickets-eventos%22) | POC Centralizador | CRM | 6 |
| [atendimento-zendesk-worker-dashboard-metricas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-dashboard-metricas%22) | POC Centralizador | Radar Atendimento | 6 |
| [atendimento-zendesk-worker-inativacao-empresas](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-inativacao-empresas%22) | POC Centralizador | CRM | 6 |
| [atendimento-zendesk-worker-tickets](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-tickets%22) | POC Centralizador | CRM | 4 |
| [process-atendimento-zendesk](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22process-atendimento-zendesk%22) | POC Centralizador | PC-ATENDIMENTO | 2 |
| [atendimento-zendesk-worker-painel-export](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22atendimento-zendesk-worker-painel-export%22) | POC Centralizador | CRM | 2 |
| [Experts (every 10m)](https://grafana.ctbz.com.br/alerting/list?search=group%3A%22Experts%20%28every%2010m%29%22) | Experts | EXPERTS | 1 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

- [CRM - Atendimento Zendesk](https://uptime-kuma.ctbz.com.br/dashboard/112): `api-gateway.ctbz.prd/zendesk/api/v1/healthz` (status page [`canais`](https://uptime-kuma.ctbz.com.br/status/canais))

## Relacionadas

- [[alerta-grafana-agregador-conversa]]
