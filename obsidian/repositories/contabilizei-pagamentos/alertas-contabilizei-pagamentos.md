---
name: alertas-contabilizei-pagamentos
description: "Alertas do contabilizei-pagamentos: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - contabilizei-pagamentos
repositorio: contabilizei-pagamentos
atualizado_em: 2026-12-23
---

# Alertas de contabilizei-pagamentos

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [Total de instâncias   0 - GAE do contabilizei-pagamentos](https://grafana.ctbz.com.br/alerting/grafana/aeqqov144xs00b/view) | Billing | (policy) |
| [CloudTask 'atualizacao-cobranca-delayed' está parada: Processamento de Pagamentos Interrompido](https://grafana.ctbz.com.br/alerting/grafana/feygd787m64u8a/view) | Billing | BILLING |
| [Cloud Tasks - Tentativas de tarefa indisponível > 5](https://grafana.ctbz.com.br/alerting/grafana/ce75d0off42dcf/view) | Alertas | (policy) (pausada) |

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
