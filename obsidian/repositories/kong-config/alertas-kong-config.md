---
name: alertas-kong-config
description: "Alertas do kong-config: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - kong-config
repositorio: kong-config
atualizado_em: 2026-12-23
---

# Alertas de kong-config

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Nenhum encontrado.

## Grafana

| Regra | Pasta | Destino |
| --- | --- | --- |
| [\[WARNING\] Saúde — Kong — 5xx gerado pelo gateway (%) — kong-gateway](https://grafana.ctbz.com.br/alerting/grafana/fg7z18nnnfitcd/view) | POC Centralizador | PC-DEVOPS |
| [\[CRITICAL\] Saúde — Kong — 5xx gerado pelo gateway (%) — kong-gateway](https://grafana.ctbz.com.br/alerting/grafana/fg7z18nnpxf5sb/view) | POC Centralizador | PC-DEVOPS |
| [\[WARNING\] Saúde — Kong — latência própria P95 (ms) — kong-gateway](https://grafana.ctbz.com.br/alerting/grafana/ag7z18nnsfbi8d/view) | POC Centralizador | PC-DEVOPS |
| [\[CRITICAL\] Saúde — Kong — latência própria P95 (ms) — kong-gateway](https://grafana.ctbz.com.br/alerting/grafana/dg7z18nnux7uoe/view) | POC Centralizador | PC-DEVOPS |
| [\[WARNING\] Saúde — Kong — banco de configuração alcançável — kong-gateway](https://grafana.ctbz.com.br/alerting/grafana/cg7z18nnxf474b/view) | POC Centralizador | PC-DEVOPS |
| [\[CRITICAL\] Saúde — Kong — banco de configuração alcançável — kong-gateway](https://grafana.ctbz.com.br/alerting/grafana/eg7z18nnzx0jkb/view) | POC Centralizador | PC-DEVOPS |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`.

## Uptime Kuma

- [Kong Produção](https://uptime-kuma.ctbz.com.br/dashboard): `api-gateway.ctbz.prd/status/ready` (fora das status pages do time; o link abre o painel geral)
