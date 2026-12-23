---
name: alertas-microsservico-agrupamento-guias
description: "Alertas do microsservico-agrupamento-guias: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - microsservico-agrupamento-guias
repositorio: microsservico-agrupamento-guias
atualizado_em: 2026-12-23
---

# Alertas de microsservico-agrupamento-guias

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-alertas-experts-canais]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [\[WARNING\] Latencia P95 — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/dfwkhzetbwkqoc/view) | POC Centralizador | PC-IMPOSTOS |
| [\[CRITICAL\] Latencia P95 — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/afwkhzetje9s0b/view) | POC Centralizador | PC-IMPOSTOS |
| [\[WARNING\] Taxa Erro 5xx — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/afwkhzetoe2gwa/view) | POC Centralizador | PC-IMPOSTOS |
| [\[CRITICAL\] Taxa Erro 5xx — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/dfwkhzetvvri8b/view) | POC Centralizador | PC-IMPOSTOS |
| [\[WARNING\] Heap (Media) — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/afwkhzeu0vk74a/view) | POC Centralizador | PC-IMPOSTOS |
| [\[CRITICAL\] Heap (Media) — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/dfwkhzeu8d98gf/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] darf-unificada: darf-unificada — Taxa de erro 5xx agregada](https://grafana.ctbz.com.br/alerting/grafana/ffwkkfzm8h7ggf/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] darf-unificada: darf-unificada — Taxa de erro 5xx agregada](https://grafana.ctbz.com.br/alerting/grafana/cfwkkfzmdh05cb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[warning\] darf-unificada: darf-unificada — Latência P95 agregada](https://grafana.ctbz.com.br/alerting/grafana/efwkkfzoqdjwgb/view) | POC Centralizador | PC-IMPOSTOS |
| [\[critical\] darf-unificada: darf-unificada — Latência P95 agregada](https://grafana.ctbz.com.br/alerting/grafana/bfwkkfzovdclcf/view) | POC Centralizador | PC-IMPOSTOS |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | Experts | ATENDIMENTO CANAIS |
| [HTTP Error % • CANAIS •  CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | Experts | EXPERTS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | Experts | ATENDIMENTO CANAIS |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | Experts | EXPERTS |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

Sem monitor ainda (2026-12-23). Alvo previsto: `api-gateway.ctbz.prd/agrupamento-guias/actuator/health`; rota e consumer no Kong em prd desde 2026-12-23 ([!799](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/799)). Falta o cadastro no Kuma: [[uptime-kuma-monitorar-servico]].
