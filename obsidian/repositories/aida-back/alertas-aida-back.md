---
name: alertas-aida-back
description: "Alertas do aida-back: os do Terraform do repositório, os criados à mão no Cloud Monitoring, as regras do Grafana e o monitor do Uptime Kuma, com links"
metadata:
  type: reference
tags:
  - alertas
  - aida-back
repositorio: aida-back
atualizado_em: 2026-12-23
---

# Alertas de aida-back

Retrato de 2026-12-23. Visão geral: [[alertas-por-repositorio]]. Regras do Grafana: [[grafana-mapa-alertas]]. Monitores: [[uptime-kuma-monitores]].

## No repositório (Terraform)

Nenhum.

## Criados à mão no Cloud Monitoring

Existem em prd e não estão no Terraform deste repositório.

| Alerta | Projeto | Situação |
| --- | --- | --- |
| [24/7 - Acao de transferencia NAO registrada](https://console.cloud.google.com/monitoring/alerting/policies/16236297299458527380?project=aida-prd) | `aida-prd` | ativo |
| [Cloud Run - Latência alta aida-back](https://console.cloud.google.com/monitoring/alerting/policies/2417803266410382258?project=aida-prd) | `aida-prd` | ativo |
| [Pinecone - Fallback para PgVector Ativado](https://console.cloud.google.com/monitoring/alerting/policies/7715212779111850697?project=aida-prd) | `aida-prd` | ativo |
| [\[AIDA\] Cloud Run Revision - Pending Requests > 500](https://console.cloud.google.com/monitoring/alerting/policies/18425673906985805475?project=aida-prd) | `aida-prd` | ativo |
| [\[AIDA\] Cloud Run Revision - Request Count - 4xx 5xx > 1000](https://console.cloud.google.com/monitoring/alerting/policies/5059639692575336436?project=aida-prd) | `aida-prd` | ativo |
| [\[BETA\]\[CONTADOR-PARCEIRO\] API devolveu o grupo sem o contador](https://console.cloud.google.com/monitoring/alerting/policies/10981023156331173022?project=aida-prd) | `aida-prd` | ativo |
| [\[BETA\]\[CONTADOR-PARCEIRO\] Falha ao mover ticket para o grupo do contador](https://console.cloud.google.com/monitoring/alerting/policies/8589748759864034126?project=aida-prd) | `aida-prd` | ativo |
| [\[BETA\]\[CONTADOR-PARCEIRO\] Tickets no fluxo do contador acima do normal](https://console.cloud.google.com/monitoring/alerting/policies/8576854025899848736?project=aida-prd) | `aida-prd` | ativo |
| [\[MONITORAMENTO-JOB\] Encerramento em massa incompleto](https://console.cloud.google.com/monitoring/alerting/policies/9717406208417828952?project=aida-prd) | `aida-prd` | ativo |
| [\[MONITORAMENTO-ROTA\] Queda de volume de chamadas ao aida-back](https://console.cloud.google.com/monitoring/alerting/policies/14092506001457110905?project=aida-prd) | `aida-prd` | ativo |
| [\[NOTAS-FISCAIS\] Erros de emissão sem tratativa acima do normal (>=15 em 10 min)](https://console.cloud.google.com/monitoring/alerting/policies/16764734742905363658?project=aida-prd) | `aida-prd` | ativo |
| [\[NOTAS-FISCAIS\] Erros de emissão sem tratativa acima do normal na hora (>=10 em 1 h)](https://console.cloud.google.com/monitoring/alerting/policies/10927991289991486581?project=aida-prd) | `aida-prd` | ativo |
| [\[NOTAS-FISCAIS\] Erros informados pelo cliente sem tratativa acima do normal (>=15 em 10 min)](https://console.cloud.google.com/monitoring/alerting/policies/18336433399594888037?project=aida-prd) | `aida-prd` | ativo |
| [\[NOTAS-FISCAIS\] Transferências por erro de emissão cadastrado acima do normal (>=5 em 15 min)](https://console.cloud.google.com/monitoring/alerting/policies/504287526517728410?project=aida-prd) | `aida-prd` | ativo |
| [\[PRD\]\[Certificado\] Voucher SOLUTI corrigido pela aida](https://console.cloud.google.com/monitoring/alerting/policies/3805271161538788326?project=aida-prd) | `aida-prd` | ativo |
| [\[PRD\]\[Redis Sentinel\] Redis Indisponivel](https://console.cloud.google.com/monitoring/alerting/policies/3816424539511526386?project=aida-prd) | `aida-prd` | ativo |
| [\[TESTE\]\[ATIVACAO\] Previsão até a nota: job recusou a tabela ou falhou](https://console.cloud.google.com/monitoring/alerting/policies/15819382435667801239?project=aida-prd) | `aida-prd` | ativo |
| [\[TESTE\]\[MONITORAMENTO-LLM\] Fallback de modelo acima de 20%](https://console.cloud.google.com/monitoring/alerting/policies/1809531590121504859?project=aida-prd) | `aida-prd` | ativo |
| [\[TESTE\]\[MONITORAMENTO-LLM\] Tokens de saída fora da régua](https://console.cloud.google.com/monitoring/alerting/policies/12252835545930990478?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] ERROR: Knowledge Book indisponível — transbordo para humano](https://console.cloud.google.com/monitoring/alerting/policies/8860764339453276891?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] ERROR: instância não sobe (falha de probe) ou Cloud Run recusando requests (429)](https://console.cloud.google.com/monitoring/alerting/policies/11404635064615853634?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Alta taxa de fallback KB Agent para Pinecone](https://console.cloud.google.com/monitoring/alerting/policies/10301101500668454157?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Ausencia de chamadas ao KB Agent por 12h](https://console.cloud.google.com/monitoring/alerting/policies/5416932755555678518?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Chamadas OpenAI caindo no fallback (>=20 em 10min)](https://console.cloud.google.com/monitoring/alerting/policies/5275293676601882672?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Erros do experimento Model Fallback (>5 em 5min)](https://console.cloud.google.com/monitoring/alerting/policies/14161977219744250414?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Erros gemini-3.7-flash (>5 em 10min)](https://console.cloud.google.com/monitoring/alerting/policies/10796536553073918016?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Fallback falhas gemini-3.7-flash (>10 em 10min)](https://console.cloud.google.com/monitoring/alerting/policies/2656982504573145991?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: HubSpot recusando chamadas (429) ou cota diária < 10%](https://console.cloud.google.com/monitoring/alerting/policies/15838562327485175073?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: OCR do IPTU da plataforma indisponível](https://console.cloud.google.com/monitoring/alerting/policies/6449578811840714932?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-back-prd\] WARNING: Super Ouvidoria — falha ao consultar a lista (fail-open)](https://console.cloud.google.com/monitoring/alerting/policies/15693657593389360799?project=aida-prd) | `aida-prd` | ativo |
| [\[aida-classifier-prd\] Erros de conexão com aida-back (metadados)](https://console.cloud.google.com/monitoring/alerting/policies/12644944677338759714?project=aida-prd) | `aida-prd` | ativo |
| [\[ativacao\] Ticket sem FUP — arme sem contexto (backoff esgotado)](https://console.cloud.google.com/monitoring/alerting/policies/7524534015472950592?project=aida-prd) | `aida-prd` | ativo |
| [\[central-disparos\] Falha ao chamar o aida-back (≥ 3 em 15 min)](https://console.cloud.google.com/monitoring/alerting/policies/15036658537607039799?project=aida-prd) | `aida-prd` | ativo |

## Grafana

Nenhuma regra cita este serviço.

## Uptime Kuma

Sem monitor. Para cadastrar: [[uptime-kuma-monitorar-servico]].
