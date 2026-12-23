---
name: grafana-alertas-experts-canais
description: "As 54 regras do Grafana ligadas a Experts e Canais (destino, limiar, fonte, serviços, disparos em 30 dias) e a matriz de cobertura por serviço entre Uptime Kuma, Grafana e Cloud Monitoring"
metadata:
  type: reference
tags:
  - observabilidade
  - grafana
  - alertas
  - experts
  - canais
atualizado_em: 2026-12-23
---

# Alertas do Grafana de Experts e Canais

Retrato de 2026-12-23: **58 regras** (54 no levantamento e 4 criadas no mesmo dia) da pasta Experts, dos contact points do time ou que citam um serviço nosso. Nenhuma está pausada. Por repositório: [[alertas-por-repositorio]]. Mapa geral: [[grafana-mapa-alertas]]. Monitores de disponibilidade: [[uptime-kuma-monitores]].

## Destinos

| Contact point | Tipo | Abre IP? | Regras |
| --- | --- | --- | --- |
| `EXPERTS` | Google Chat | Não | 33 |
| `CTBZ-ALERT-POC-CENTRALIZADOR-IMPOSTOS` | Google Chat | Não; é o canal de Impostos | 10 |
| `ATENDIMENTO CANAIS` | opsgenie | Não: ligado à integração antiga de Experts | 10 |
| `ATENDIMENTO CANAIS - V2` | opsgenie | Sim, com `og_priority` P1 ou P2 | 3 |
| `CTBZ-ALERT-POC-CENTRALIZADOR-OBA` | Google Chat | Não; é o canal de Obrigações | 2 |

## Cobertura por serviço

"Fora do ar" = alguém é avisado se o serviço parar de responder. A coluna do Kuma só confirma que existe monitor; para onde ele avisa não foi verificado.

| Serviço | Kuma (fora do ar) | Grafana: taxa de erro | Outras fontes e observações |
| --- | --- | --- | --- |
| `experts-service` | ✅ | ❌ | CPU do Postgres |
| `experts-ms-nps` | ✅ | ✅ HTTP Error % | |
| `ms-relatorio-faturamento` | ✅ | ❌ | |
| `relacionamento-service` | ✅ | ❌ | o `/healthz` não testa o banco |
| `ticketing-service` | ✅ | ❌ | só limite de uso da API do Jira |
| `zendesk-agents` | ✅ | ✅ HTTP Error % | |
| `bots-api` | ✅ | ✅ HTTP Error % | 6 regras da rota `/telefone` |
| `email-service` | ✅ | ✅ HTTP Error % | falha de envio, SMTP; filas no Cloud Monitoring |
| `atendimento-canais-admin` | ✅ | ❌ | 5xx no Cloud Monitoring (não conta 429) |
| `contato-service` | ❌ | ✅ HTTP Error % | tem consumer do Kuma no Kong, mas não tem monitor |
| `microsservico-agrupamento-guias` | ❌ | ✅ HTTP Error % | 5xx, latência e heap avisam no canal de **Impostos** |
| `survey-service` | ❌ | ❌ | só DLQ, jobs do pg-boss e filas |
| `experts-nfs` | ❌ | ✅ > 2% em 5 min e "sem tráfego" | regra de IP ainda em P3 |
| `canais-adk` | ❌ | ✅ HTTP Error % e > 20% em 5 min | 5xx no Cloud Monitoring |
| `canais-certificado-digital` | ❌ | ❌ | 5xx no Cloud Monitoring, por volume (10) e não por taxa |
| `experts-api-gateway`, `experts-async-publisher` | ❌ | ✅ > 50% em 15 min | caminho do CSAT; memória e CPU no Cloud Monitoring |
| `ultimateai-webhook` | ❌ | ✅ ≥ 20 erros em 10 min | eventos da Ultimate (technical error, integração, escalonamento) |
| `function-html-to-pdf`, `function-email-holerites` | ❌ | ❌ | 5xx e log de erro no Cloud Monitoring |
| `zendesk-proxy`, `agent-eval`, `alert-monitor`, `webhook-gitlab` | ❌ | ❌ | 5xx no Cloud Monitoring, por volume (10) |
| `html-to-pdf`, `emissor-whatsapp-*`, `experts-zendesk`, `experts-twilio-metrics`, `experts-alertas` e demais functions | ❌ | ❌ | CPU e memória no Cloud Monitoring; o `emissor-whatsapp-massivo` também tem log de erro |

`HTTP Error % • CANAIS` (> 10% por 5 min) mede só quem ainda responde, então não pega serviço parado. Na queda do `experts-nfs` em 17/12 ficou só em `Pending` (o último disparo dela, às 22:23 do mesmo dia, é outro evento) ([[experts-nfs-sem-banco-egress-2026-12-17]]).

## Pontos de atenção

- **`HTTP Error %` e `Falha em chamadas a dependências` ainda citam `contabilizei-agents`**, que não tem nenhum container com esse nome no GKE de prd (`contabilizei-prod-01`, conferido em 2026-12-23).
- **As regras `• OPSGENIE` não abrem IP**: seguem no contact point antigo. A migração para o V2 está em aberto ([[abertura-automatica-ip-grafana]]).
- **Regras em par `• CHAT` e `• OPSGENIE`**: ao mudar uma, mudar a outra.

## Regras

### Cloud Run disponibilidade (every 1m)

Criadas em 2026-12-23, só no chat (`EXPERTS`), em observação. A do `canais-adk` fica no grupo separado `Canais • Cloud Run disponibilidade (every 1m)`, na mesma pasta Experts (não existe pasta de Canais). Erro = 429, 500, 503 ou 504. Fonte `GCP (Stackdriver)`, `noData: OK`, `execErrState: Error`.

| Regra | Dispara com | 30 dias (simulação) |
| --- | --- | --- |
| [`experts-nfs` sem tráfego](https://grafana.ctbz.com.br/alerting/grafana/cg85bpwqchjb4d/view) | < 10 req em 10 min, por 5 min, em dia útil das 9h às 18h | 0 |
| [`canais-adk`](https://grafana.ctbz.com.br/alerting/grafana/cg85bpwqezfnkc/view) | > 20% e ≥ 10 erros em 5 min, por 2 min | 0 |
| [`experts-api-gateway`](https://grafana.ctbz.com.br/alerting/grafana/cg85bpwqhhc00f/view) | > 50% e ≥ 5 erros em 15 min, por 2 min | 0 |
| [`experts-async-publisher`](https://grafana.ctbz.com.br/alerting/grafana/dg85bpwqjz8cgf/view) | > 50% e ≥ 5 erros em 15 min, por 2 min | 0 |

Os dois últimos estão no caminho do CSAT: Zendesk → `experts-api-gateway` → `experts-async-publisher` → Pub/Sub (`zendesk-trigger.p2p.csat-survey`) → `survey-service`. Se um deles cair, o pedido nem chega à fila e nenhum alerta de DLQ percebe.

O `canais-adk` ficou em 20% porque, com 10%, dispararia em 30/11 e 17/12 por erro de uma rota só (`copilot_actions_agent`), com o serviço no ar.

"Disparos" = quantas vezes uma instância da regra entrou em `Alerting` de 23/11 a 23/12/2026 (uma regra por serviço ou fila pode ter várias). Último disparo em BRT.

### Email Service Envios (every 1m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [Email Service - falha permanente de envio](https://grafana.ctbz.com.br/alerting/grafana/bfy9kmfj8wmwwb/view) | EXPERTS | > 0 (0s) | Mimir | — | OK/KeepLast | 0 |
| [Email Service - latencia p95 do SMTP alta](https://grafana.ctbz.com.br/alerting/grafana/cfy9kmfjiw8aoe/view) | EXPERTS | > 4000 (5m) | Mimir | — | OK/KeepLast | 4 (último 2026-12-15 12:55) |

### Experts (every 10m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [agregador-conversa-sub • atendimento-zendesk](https://grafana.ctbz.com.br/alerting/grafana/fej3urtlra3nka/view) | EXPERTS | > 2700 (20m) | GCP | — | KeepLast/KeepLast | 0 |
| [Agents • Latência Média de Resposta](https://grafana.ctbz.com.br/alerting/grafana/dfd5cn9yhb0g0f/view) | EXPERTS | > 15000 (10m) | Mimir | contabilizei-agents | OK/KeepLast | 0 |

### Experts (every 1m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [High CPU Usage • Postgres](https://grafana.ctbz.com.br/alerting/grafana/eermc9036cge8d/view) | EXPERTS | > 0.85 (2m) | GCP | — | NoData/Error | 7 (último 2026-12-16 20:40) |
| [BullMQ Queue Depth](https://grafana.ctbz.com.br/alerting/grafana/efnjdytxkfxmoc/view) | EXPERTS | > 10 (1m) | Mimir | — | KeepLast/KeepLast | 0 |
| [BullMQ Queue Depth (delayed)](https://grafana.ctbz.com.br/alerting/grafana/efs6m0b54mygwd/view) | EXPERTS | > 30 (2m) | Mimir | — | OK/OK | 36 (último 2026-12-21 11:28) |
| [HTTP Error % • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cfurfmmz2of0ga/view) | ATENDIMENTO CANAIS | > 10 (5m) | Mimir | experts-nfs, experts-ms-nps, zendesk-agents, bots-api, canais-adk, contato-service, email-service, microsservico-agrupamento-guias, contabilizei-agents | OK/OK | 12 (último 2026-12-17 22:23) |
| [HTTP Error % • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/ffurja9a28q2oc/view) | EXPERTS | > 10 (5m) | Mimir | experts-nfs, experts-ms-nps, zendesk-agents, bots-api, canais-adk, contato-service, email-service, microsservico-agrupamento-guias, contabilizei-agents | OK/OK | 12 (último 2026-12-17 22:23) |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6q8i68f/view) | ATENDIMENTO CANAIS | > 20 falhas e > 20% (5m) | Mimir | experts-nfs, experts-ms-nps, zendesk-agents, bots-api, canais-adk, contato-service, email-service, microsservico-agrupamento-guias, contabilizei-agents | OK/OK | 0 |
| [Falha em chamadas a dependências (401/403/5xx) • CANAIS • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg17obe6v8av4c/view) | EXPERTS | > 20 falhas e > 20% (5m) | Mimir | experts-nfs, experts-ms-nps, zendesk-agents, bots-api, canais-adk, contato-service, email-service, microsservico-agrupamento-guias, contabilizei-agents | OK/OK | 0 |

### Experts (every 5m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [Ticketing Service • Jira API Rate limit](https://grafana.ctbz.com.br/alerting/grafana/aej3vvwmo35s0d/view) | EXPERTS | > 0 (5m) | Mimir | — | KeepLast/KeepLast | 0 |
| [Jira 4XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/afp8qsv3ccy68c/view) | EXPERTS | > 5 (5m) | Mimir | experts-nfs, experts-ms-nps, zendesk-agents, bots-api, canais-adk, email-service, contabilizei-agents | OK/KeepLast | 0 |
| [Jira 5XX Rate %](https://grafana.ctbz.com.br/alerting/grafana/efp8qw2z0s7b4e/view) | EXPERTS | > 5 (5m) | Mimir | experts-nfs, experts-ms-nps, zendesk-agents, bots-api, canais-adk, email-service, contabilizei-agents | KeepLast/KeepLast | 0 |
| [Pub/Sub Error Rate](https://grafana.ctbz.com.br/alerting/grafana/ffrpqqwcl4pogb/view) | EXPERTS | > 10 (5m) | GCP | — | KeepLast/KeepLast | 28 (último 2026-12-21 20:21) |
| [CSAT • Taxa de erro do ativo WhatsApp por source](https://grafana.ctbz.com.br/alerting/grafana/cg2iy3hrzo8hsd/view) | EXPERTS | > 0.2 (10m) | Mimir | — | OK/KeepLast | 0 |
| [CSAT • DLQ do callback whatsapp-ativo-status com mensagens](https://grafana.ctbz.com.br/alerting/grafana/dg2iy3hs4o16od/view) | EXPERTS | > 0 (15m) | GCP | survey-service | OK/KeepLast | 0 |
| [CSAT • Taxa de erro do ativo WhatsApp por source • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/cg2lkpga8ouf4a/view) | ATENDIMENTO CANAIS | > 0.2 (10m) | Mimir | — | OK/KeepLast | 0 |
| [Survey • Jobs do pg-boss com falha por fila](https://grafana.ctbz.com.br/alerting/grafana/eg44761kx5clcb/view) | EXPERTS | > 0 (0s) | Mimir | survey-service | OK/KeepLast | 1 (último 2026-11-23 14:41) |
| [CSAT • CSAT/FUP perdido (DLQ csat.window.dlq)](https://grafana.ctbz.com.br/alerting/grafana/eg4lam5nr905cf/view) | EXPERTS | > 0 (0s) | Mimir | — | OK/KeepLast | 0 |
| [CSAT • CSAT/FUP perdido (DLQ csat.window.dlq) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/eg4lam5nw8su8e/view) | ATENDIMENTO CANAIS | > 0 (0s) | Mimir | — | OK/KeepLast | 0 |

### OPSGENIE • Canais

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [High CPU Usage • Postgres • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/efss23jbifwg0b/view) | ATENDIMENTO CANAIS | > 0.85 (5m) | GCP | — | OK/OK | 1 (último 2026-12-11 19:31) |

### UltimateAI IP automático (every 1m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [UltimateAI - Technical error em 3+ bots (≥2 em 5 min cada) • IP](https://grafana.ctbz.com.br/alerting/grafana/ag3t0pjywj3eof/view) **P1** | ATENDIMENTO CANAIS - V2 | > 2.5 (3m) | GCP | ultimateai-webhook | OK/KeepLast | 0 |
| [UltimateAI - Technical error em volume (soma dos bots ≥100 em 5 min) • IP](https://grafana.ctbz.com.br/alerting/grafana/dg3t0pjz1iw3kd/view) **P1** | ATENDIMENTO CANAIS - V2 | > 99.5 (5m) | GCP | ultimateai-webhook | OK/KeepLast | 0 |

### UltimateAI Jornada (every 1m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [UltimateAI - Falha de integração backend por integração (≥10 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/dfzttzsaodipse/view) | EXPERTS | > 9.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 12 (último 2026-12-17 16:30) |
| [UltimateAI - Falha de escalonamento para humano (≥3 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/bfzttzsatdbeoe/view) | EXPERTS | > 2.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 0 |
| [UltimateAI - Technical error enviado no chat (≥10 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/cfzttzsb0v0g0e/view) | EXPERTS | > 9.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 0 |
| [UltimateAI - Action Failed acima do normal (≥50 em 5 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/cfzttzsb8cphcc/view) | EXPERTS | > 49.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 0 |
| [UltimateAI - Falha de integração backend por integração (≥10 em 5 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/afzuiti52ultsd/view) | ATENDIMENTO CANAIS | > 9.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 12 (último 2026-12-17 16:30) |
| [UltimateAI - Falha de escalonamento para humano (≥3 em 5 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/ffzuiti57ueioa/view) | ATENDIMENTO CANAIS | > 2.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 0 |
| [UltimateAI - Webhook respondendo erro (≥20 em 10 min) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/dfzuizzdajri8a/view) | EXPERTS | > 19.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 1 (último 2026-12-03 09:59) |
| [UltimateAI - Webhook respondendo erro (≥20 em 10 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/efzuizzdfjk74d/view) | ATENDIMENTO CANAIS | > 19.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 1 (último 2026-12-03 09:59) |
| [UltimateAI - Technical error enviado no chat (≥10 em 5 min) • OPSGENIE](https://grafana.ctbz.com.br/alerting/grafana/dfzuj16itedc0d/view) | ATENDIMENTO CANAIS | > 9.5 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 0 |
| [UltimateAI: chamada ao webhook de IP fora do allowlist](https://grafana.ctbz.com.br/alerting/grafana/dfzuu1agg7myoc/view) | EXPERTS | > 20 (0s) | GCP | ultimateai-webhook | OK/KeepLast | 0 |

### UltimateAI Telefone (every 1m)

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [Ultimate AI - /telefone - 400 PARAMETRO_OBRIGATORIO](https://grafana.ctbz.com.br/alerting/grafana/efxuni0dkahogd/view) | EXPERTS | > 0 (0s) | Loki | bots-api | OK/OK | 0 |
| [Ultimate AI - /telefone - 404 CONTATO_NAO_ENCONTRADO](https://grafana.ctbz.com.br/alerting/grafana/bfxuni0dpaadcb/view) | EXPERTS | > 0 (0s) | Loki | bots-api | OK/OK | 0 |
| [Ultimate AI - /telefone - 500 ERRO_INTERNO](https://grafana.ctbz.com.br/alerting/grafana/dfxuni0dua328b/view) | EXPERTS | > 0 (0s) | Loki | bots-api | OK/OK | 0 |
| [Ultimate AI - /telefone - 502 FALHA_CONTATO_SERVICE](https://grafana.ctbz.com.br/alerting/grafana/dfxuni0e49og0c/view) | EXPERTS | > 0 (0s) | Loki | bots-api | OK/OK | 0 |
| [Ultimate AI - /telefone - 502 recorrente (contato-service)](https://grafana.ctbz.com.br/alerting/grafana/efxuni0e99h4we/view) | ATENDIMENTO CANAIS | > 1 (0s) | Loki | bots-api | OK/OK | 0 |
| [Ultimate AI - /telefone - sucesso (200)](https://grafana.ctbz.com.br/alerting/grafana/dfxuni0ee99tsa/view) | EXPERTS | > 0 (0s) | Loki | bots-api | OK/OK | 0 |

### experts-nfs IP automático

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [experts-nfs - Taxa de 5xx > 2% em 5 min (mín. 30 5xx) • IP](https://grafana.ctbz.com.br/alerting/grafana/bg7nusfuyae4ga/view) **P3** | ATENDIMENTO CANAIS - V2 | > 2 (2m) | GCP | experts-nfs | OK/Error | 0 |
| [experts-nfs - Taxa de 5xx > 2% em 5 min (mín. 30 5xx) • CHAT](https://grafana.ctbz.com.br/alerting/grafana/fg7nv3mibk6bkc/view) | EXPERTS | > 2 (2m) | GCP | experts-nfs | OK/Error | 0 |

### microsservico-agrupamento-guias

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [[WARNING] Latencia P95 — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/dfwkhzetbwkqoc/view) | PC-IMPOSTOS | > 0.2 (10m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[CRITICAL] Latencia P95 — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/afwkhzetje9s0b/view) | PC-IMPOSTOS | > 1 (5m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[WARNING] Taxa Erro 5xx — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/afwkhzetoe2gwa/view) | PC-IMPOSTOS | > 1 (5m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[CRITICAL] Taxa Erro 5xx — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/dfwkhzetvvri8b/view) | PC-IMPOSTOS | > 5 (2m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[WARNING] Heap (Media) — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/afwkhzeu0vk74a/view) | PC-IMPOSTOS | > 80 (15m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[CRITICAL] Heap (Media) — microsservico-agrupamento-guias](https://grafana.ctbz.com.br/alerting/grafana/dfwkhzeu8d98gf/view) | PC-IMPOSTOS | > 95 (10m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |

### process-darf-unificada

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [[warning] darf-unificada: darf-unificada — Taxa de erro 5xx agregada](https://grafana.ctbz.com.br/alerting/grafana/ffwkkfzm8h7ggf/view) | PC-IMPOSTOS | > 2 (10m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[critical] darf-unificada: darf-unificada — Taxa de erro 5xx agregada](https://grafana.ctbz.com.br/alerting/grafana/cfwkkfzmdh05cb/view) | PC-IMPOSTOS | > 5 (5m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[warning] darf-unificada: darf-unificada — Latência P95 agregada](https://grafana.ctbz.com.br/alerting/grafana/efwkkfzoqdjwgb/view) | PC-IMPOSTOS | > 2 (10m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |
| [[critical] darf-unificada: darf-unificada — Latência P95 agregada](https://grafana.ctbz.com.br/alerting/grafana/bfwkkfzovdclcf/view) | PC-IMPOSTOS | > 8 (5m) | Mimir | microsservico-agrupamento-guias | OK/OK | 0 |

### process-finalizacao-folha

| Regra | Destino | Limiar (`for`) | Fonte | Serviços | noData / erro | Disparos 30d |
| --- | --- | --- | --- | --- | --- | --- |
| [[warning] finalizacao-folha: Finalização Folha — Erros de publicação (dominio-folha-mensal-finalizada)](https://grafana.ctbz.com.br/alerting/grafana/ffwkhyx99liwwe/view) | PC-OBA | > 1 (5m) | GCP | email-holerites | OK/OK | 0 |
| [[critical] finalizacao-folha: Finalização Folha — Erros de publicação (dominio-folha-mensal-finalizada)](https://grafana.ctbz.com.br/alerting/grafana/ffwkhyx9elblsc/view) | PC-OBA | > 5 (2m) | GCP | email-holerites | OK/OK | 0 |

`PC-` abrevia `CTBZ-ALERT-POC-CENTRALIZADOR-`. A nota não guarda as queries: abrir a regra pelo link.
