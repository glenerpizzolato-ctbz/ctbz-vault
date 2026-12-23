---
name: alertas-por-repositorio
description: "Um link por repositório para os alertas dele: Terraform, criados à mão no Cloud Monitoring, Grafana e Uptime Kuma, com a contagem de cada um"
metadata:
  type: reference
tags:
  - observabilidade
  - alertas
atualizado_em: 2026-12-23
---

# Alertas por repositório

Retrato de 2026-12-23. Cada repositório tem a nota `alertas-<repo>`, com os links dos alertas em quatro lugares: Terraform do repositório, criados à mão no Cloud Monitoring, Grafana e Uptime Kuma.

- **+ geral**: também é coberto por um alerta que vale para todo Cloud Run do projeto.
- **Grafana** conta as regras que citam o serviço; uma regra pode aparecer em vários repositórios.
- A ligação foi feita pelo nome do serviço: alerta que não cita o nome não aparece. Cloud Monitoring conferido em `contabilizei-experts-prd`, `atendimento-canais-prd`, `contabilizei-prod-01`, `contabilizei-crm` e `aida-prd`.

Ao criar ou apagar um alerta, atualizar a nota do repositório.

## Experts e Canais

| Repositório | Terraform | À mão (ativos) | Grafana | Uptime Kuma |
| --- | --- | --- | --- | --- |
| [[alertas-agent-eval\|agent-eval]] | — | — + geral | — | ❌ |
| [[alertas-atendimento-canais-admin\|atendimento-canais-admin]] | — | — + geral | — | ✅ |
| [[alertas-bots-api\|bots-api]] | 1 | — | 12 | ✅ |
| [[alertas-canais-adk\|canais-adk]] | — | — + geral | 7 | ❌ |
| [[alertas-canais-certificado-digital\|canais-certificado-digital]] | — | — + geral | — | ❌ |
| [[alertas-contabilizei-agents\|contabilizei-agents]] | — | 4 | 7 | ❌ |
| [[alertas-contato-service\|contato-service]] | 1 | 1 | 5 | ❌ |
| [[alertas-email-service\|email-service]] | 3 | — | 8 | ✅ |
| [[alertas-emissor-whatsapp\|emissor-whatsapp]] | — | — | — | ❌ |
| [[alertas-emissor-whatsapp-reports\|emissor-whatsapp-reports]] | — | — + geral | — | ❌ |
| [[alertas-experts-alertas\|experts-alertas]] | — | — + geral | — | ❌ |
| [[alertas-experts-api-gateway\|experts-api-gateway]] | — | 2 + geral | 1 | ❌ |
| [[alertas-experts-async-publisher\|experts-async-publisher]] | — | — + geral | 1 | ❌ |
| [[alertas-experts-functions\|experts-functions]] | 4 | — + geral | 2 | ❌ |
| [[alertas-experts-ms-nps\|experts-ms-nps]] | — | — | 6 | ✅ |
| [[alertas-experts-nfs\|experts-nfs]] | 3 | 2 + geral | 9 | ❌ |
| [[alertas-experts-service\|experts-service]] | — | — | — | ✅ |
| [[alertas-experts-tarefas-assessor\|experts-tarefas-assessor]] | — | — + geral | — | ❌ |
| [[alertas-html-to-pdf\|html-to-pdf]] | — | — + geral | — | ❌ |
| [[alertas-meta-webhooks\|meta-webhooks]] | 3 | — | — | ❌ |
| [[alertas-microsservico-agrupamento-guias\|microsservico-agrupamento-guias]] | — | — | 14 | ❌ |
| [[alertas-ms-relatorio-faturamento\|ms-relatorio-faturamento]] | — | — | — | ✅ |
| [[alertas-relacionamento-service\|relacionamento-service]] | — | — | — | ✅ |
| [[alertas-survey-service\|survey-service]] | 2 | — | 6 | ❌ |
| [[alertas-ticketing-service\|ticketing-service]] | — | — | 1 | ✅ |
| [[alertas-ultimateai-webhook\|ultimateai-webhook]] | — | — + geral | 12 | ❌ |
| [[alertas-webhook-gitlab\|webhook-gitlab]] | — | — + geral | — | ❌ |
| [[alertas-zendesk-agents\|zendesk-agents]] | — | — | 6 | ✅ |
| [[alertas-zendesk-proxy\|zendesk-proxy]] | — | — + geral | — | ❌ |

## Outros times

| Repositório | Terraform | À mão (ativos) | Grafana | Uptime Kuma |
| --- | --- | --- | --- | --- |
| [[alertas-aida-back\|aida-back]] | — | 33 | — | ❌ |
| [[alertas-aida-classifier\|aida-classifier]] | — | 3 | — | ❌ |
| [[alertas-atendimento-api-gateway\|atendimento-api-gateway]] | — | 1 | — | ✅ |
| [[alertas-atendimento-zendesk\|atendimento-zendesk]] | — | 33 | 166 | ✅ |
| [[alertas-contabilizei-abertura\|contabilizei-abertura]] | — | — | 25 | ✅ |
| [[alertas-contabilizei-crm-webhooks\|contabilizei-crm-webhooks]] | — | 2 | 21 | ❌ |
| [[alertas-contabilizei-impostos\|contabilizei-impostos]] | — | — | 130 | ❌ |
| [[alertas-contabilizei-movimentacao-back\|contabilizei-movimentacao-back]] | — | 1 | 73 | ✅ |
| [[alertas-contabilizei-pagamentos\|contabilizei-pagamentos]] | — | — | 3 | ❌ |
| [[alertas-experts-contabil\|experts-contabil]] | — | 1 | — | ❌ |
| [[alertas-file-transcriber\|file-transcriber]] | — | 1 | — | ❌ |
| [[alertas-fintech-payments\|fintech-payments]] | — | — | 29 | ✅ |
| [[alertas-kong-config\|kong-config]] | — | — | 6 | ✅ |
| [[alertas-monitoria-ia\|monitoria-ia]] | — | — | 5 | ❌ |
| [[alertas-plataforma-back-worker\|plataforma-back-worker]] | — | — | 6 | ❌ |
| [[alertas-plataforma-central-rotinas\|plataforma-central-rotinas]] | — | — | 8 | ❌ |
| [[alertas-plataforma-crm-web\|plataforma-crm-web]] | — | 1 | 20 | ✅ |
| [[alertas-plataforma-faturamento-worker\|plataforma-faturamento-worker]] | — | — | 61 | ❌ |
| [[alertas-plataforma-fopag-worker\|plataforma-fopag-worker]] | — | — | 40 | ❌ |
| [[alertas-plataforma-importacao-notas-worker\|plataforma-importacao-notas-worker]] | — | — | 28 | ❌ |
| [[alertas-plataforma-web\|plataforma-web]] | — | — | 72 | ❌ |
| [[alertas-saude-empresa-pendencias\|saude-empresa-pendencias]] | — | — | 16 | ❌ |
| [[alertas-sentinela-atendimento\|sentinela-atendimento]] | — | 4 | — | ❌ |

## Sem nota

Repositórios do vault em que nenhum alerta foi encontrado: agrupamento-guias-service, aida-front, aida-knowledge, arquitetura, atalhos, atendimento-zendesk-cronjob, back-games-on-the-schedule, cnpj-alfanumerico, contabilizei-abertura-BB, contabilizei-back-core, contabilizei-crm-widget-window, contabilizei-front, contabilizei-front-admin, contabilizei-front-vue, contabilizei-guias, ctbz-acessos, ctbz-cli, ctbzapp-utils, dev-tools, downdetector, environments, experts-admin, experts-bpmn, experts-bruno, experts-dominios-functions, experts-drawio, experts-erd, experts-excalidraw, experts-scripts, experts-shell, experts-twilio, experts-twilio-flows, experts-zendesk, firestore-to-bigquery, flow, front-admin, front-games-on-the-schedule, front-practice-conversation, front-rotating-pairs, front-tenteador, glener10, html-share, impostos-scheduler, invite-nps-whatsapp, js-libraries, k8s-configmap, llm-liaa-payment-receipt, llm-multimodel-response-aggregator, llm-voice-translation, local-dev, mcp-notas-fiscais, migrations, obsidian, oi-contabilizei-functions, pipeline, plataforma-app-config, plataforma-monolito, poc-iac, proxy-feature-flags-gitlab, rbac-poc, relacionamento-admin, relatorio-faturamento-admin, rinha-ai-revisors, sla-scripts, sql2bq, tarefas-assessor-admin, team-kb, team-knowledge-base, teste-e2e-plataforma-crm, tf-cloudrun, ultimate-ai-bpmn, ultimate-as-a-code, ultimate-ia, vault-roleset, zendeskapp-concierge, zendeskapp-dados-basicos-cliente, zendeskapp-timeline, zendeskapp-warnings-and-messages, zendeskapp-whatsapp-ativo, zendeskbot-functions.
