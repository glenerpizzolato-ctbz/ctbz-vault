---
name: ecossistema-concierge
description: "Mapa do ecossistema Concierge e Copilot (atendimento Experts e BP no WhatsApp/Zendesk): o que é cada sistema, os três sentidos de 'Concierge', repositórios, como conversam (HTTP, Pub/Sub, Firestore), telas de gestão, flags, infra e linha do tempo no Jira"
metadata:
  type: reference
tags:
  - concierge
  - copilot
  - canais-adk
  - zendesk-agents
  - aida-back
  - zendeskapp-concierge
fonte: "código na master de 14/12/2026 (canais-adk 75b6601, zendesk-agents 6322301, aida-back 04406c225, zendeskapp-concierge 0cec23e, atendimento-zendesk 8b73d268b, experts-nfs 4663a20b, bots-api 54fff17, canais-certificado-digital 948a1aa), notas ultimate/*, catálogo infra/*, Jira (épicos PRD-82583, PRD-117320, PRD-129330) e a proposta [[proposta-procuracao-prd-179479]]"
atualizado_em: 2026-12-14
---

# Ecossistema Concierge e Copilot

Retrato de 14/12/2026, validado no código. O detalhe de cada repositório (com arquivo e linha) está nas notas dele; esta nota liga as pontas. Quem atende cada plano está em [[planos-e-funcionalidades]] e como rodar e testar tudo em [[rodar-e-testar-ecossistema-concierge]]. Resumo visual: artefato [[mapa-concierge-copilot]].

## Os três sentidos de "Concierge"

| Nome | O que é | Onde |
| --- | --- | --- |
| Concierge da AIDA (2024, épico `PRD-82583`) | O pipeline de resposta da IA do aida-back (reescrita, Jarvis, estratégias, envio automático). O nome ficou no código. É ele que atende o BP nos grupos `AIDA …` que a Ultimate derruba: o "concierge vindo da Ultimate" | `aida-back` `contabilizeiai/services/concierge/*`, rotas `/auth/concierge/*` |
| App "Assistente Inteligente" (`zendeskapp-concierge`) | Barra lateral do ticket no Zendesk para o assessor: sugestão do copilot, Central de Ações (copilot actions), Copibook, procuração e-CAC | `zendeskapp-concierge` + BFF `atendimento-zendesk` |
| Concierge Experts (`concierge_experts`, épico `PRD-117320`, jun/2025) | A **triagem por IA** no WhatsApp para clientes Experts, que substituiu o menu da Ultimate: emite/cancela NF, recalcula guia, certificado digital, retorno de aviso de guias, transfere para assessoria | agente no `canais-adk`, orquestrado pelo `zendesk-agents` |

## Sistemas e repositórios

| Sistema | Repositório | Papel | Onde roda |
| --- | --- | --- | --- |
| Bot de WhatsApp | `ultimate-as-a-code` (config da Ultimate) | Porta de entrada de **todos** os planos: autentica, lê flags e derruba o ticket num grupo do Zendesk | SaaS Ultimate ([[_ultimate-indice]]) |
| Flags e dados da empresa | `bots-api` | `flags_empresas_v2` (`allow_concierge_experts`, `allow_concierge_experts_cd`), empresa, horário | GKE `atendimento-canais-*` ([[concierge-bots-api]]) |
| Orquestrador | `zendesk-agents` | Ouve webhooks do Zendesk, escolhe o agente pelo **grupo** do ticket, chama o canais-adk (ou Mastra/contabilizei-agents legado), aplica os envelopes; dono do copilot actions | GKE `crm-dev`/`crm-prd` ([[visao-geral-zendesk-agents]], [[copilot-actions]]) |
| Agentes Google ADK | `canais-adk` | `concierge_experts` (+ subagentes NF, NF exterior, CD), `copilot` (Experts), `copilot_actions_agent`, `copilot_consultor`, `customer_summary`, NF v3/massivo | Cloud Run `canais-adk-dev`/`-prd` ([[visao-geral-canais-adk]], [[agentes-canais-adk]]) |
| IA do BP e copilot legado | `aida-back` | Autopilot/copilot nos grupos AIDA (estratégias ADK via contador-inteligente e Default/Jarvis), copilot Experts legado, envio automático, grava sugestões no Firestore | Cloud Run `aida-back-dev` (aida-stg) / `-prd` (aida-prd) ([[concierge-e-copilot-aida-back]]) |
| Telas de supervisão AIDA | `aida-front` | Controle Copilot (`ai_flag`), comunicações, horários, blocklist, simulador | ([[concierge-copilot-aida-front]]) |
| App do assessor | `zendeskapp-concierge` | Sidebar do ticket | Zendesk app_id 1036705 dev / 1036708 prd ([[visao-geral-zendeskapp-concierge]]) |
| BFF dos apps | `atendimento-zendesk` | `/zendeskapps/concierge/*`: repassa ao zendesk-agents, experts-nfs, experts-service, aida-memoria; único que grava no Zendesk (tópicos `atendimento-zendesk-*`) | GKE `crm*` ([[concierge-atendimento-zendesk]]) |
| Nota fiscal | `experts-nfs` | Elegibilidade (cache Redis 1 h), emitir, cancelar, PDF, recorrência, massivo; MCPs para o ADK | Cloud Run `contabilizei-experts-*` ([[concierge-experts-nfs]]) |
| Certificado digital | `canais-certificado-digital` | `/v1/cd/*` (HMAC) para o subagente de CD, webview do cliente, fila expressa | Cloud Run `atendimento-canais-*`, ingress interno ([[visao-geral-canais-certificado-digital]]) |
| Painel do time | `atendimento-canais-admin` | Flags de empresas, Liberações do Copilot, Experimentos de Modelo, dashboards, sessões, chat de testes | Cloud Run `atendimento-canais-admin-*`, `admin.ctbz.com.br` ([[_atendimento-canais-admin-indice]]) |
| Avaliação | `agent-eval` | `POST /score` para o envio automático do copilot | Cloud Run |

## Como conversam

1. WhatsApp → Sunshine Conversations → **Ultimate**. A Ultimate chama bots-api (flags `FLAGS_V2`, horário), atendimento-zendesk e plataforma-crm-web, e transfere o ticket para um grupo.
2. Webhooks do Zendesk → Pub/Sub `zendesk-webhooks-{tickets,conversations,messages,comments}` (projeto `contabilizei-crm*`).
   - `zendesk-agents` assina tickets e conversations: grupo `Concierge Experts [EXPERTS]` (`29190745372444`) → `concierge_experts` no canais-adk (`POST /apps/{agent}/users/{cnpj}/sessions/{conversationId}-{ticketId}` + `POST /v2/agents/{agent}`, ID token, timeout 4 min).
   - `aida-back` assina messages/tickets/comments por push (`/auth/zendesk_worker/*`) → Cloud Task `aida-autopilot-new-message` → `strategy_picker`. Só age se o responsável do ticket tem `ai_flag` (autopilot ou copilot).
3. canais-adk → bots-api, experts-nfs (MCP + HTTP), canais-certificado-digital, experts-service, ms-nps, aida-back (funções), Firestore `aida-memoria`/`aida-jarvis`, MCP `platform-actions` do zendesk-agents (recálculo de guia).
4. Volta: envelopes `MESSAGE`/`ACTION` (`TICKET_UPDATE`, `TICKET_CLOSE`, `TRANSFER_PENDING`) → zendesk-agents → tópicos `atendimento-zendesk-enviar-mensagem-sunshine`, `-atualizar-ticket`, `-enviar-arquivo-ticket` → atendimento-zendesk grava no Zendesk. O aida-back publica nos mesmos tópicos.
5. Copilot (sugestão de resposta): aida-back gera (Jarvis ou, para Experts com `canais_adk_mode`, o agente `copilot` do canais-adk) e grava no Firestore do CRM `AIDA/<ticket>` e `concierge_sugestoes/<ticket>`; o app escuta. Envio automático: `ai_flag.resposta_automatica` + `automatic-sending-eval` (canais-adk → agent-eval).
6. Copilot actions: gatilho (classificação `NOTA FISCAL` em `aida-classifier-classification-event`, dicionário, ticket sem conversa ou botão manual) → zendesk-agents → `copilot_actions_agent` no canais-adk → sugestões em Firestore `copilot_actions` → app → assessor aprova → BFF → `POST /copilot/actions` → experts-nfs / `impostos_solicitar_recalculo_guia`. Resultado volta por `experts-nfs.bcast.nfs.result` / `.cancelamento.result`.
7. Métricas: Pub/Sub `contabilizei-agents.bcast.metrics` (aida-*) → BigQuery `contabilizei-data.contabilizei_agents_raw.ctbz_agents_metrics`.

## Telas de gestão

| Tela | Onde | O que gerencia |
| --- | --- | --- |
| Flags de Empresas | `admin.ctbz.com.br/bots/flags` (atendimento-canais-admin → bots-api) | Rollout do Concierge por CNPJ: `allow_concierge_experts`, `allow_concierge_experts_cd` (gravar **sem telefone**, senão é ignorada) |
| Liberações do Copilot | admin `/copilot-flags` → zendesk-agents `/admin/copilot-flags` → Firestore `copilot_flags` | Interruptores por atendente (hoje só o Copibook/consultor lê) |
| Experimentos de Modelo | admin `/bots/model-experiments` → canais-adk `/admin/{models,experiments}` | A/B de modelo de `concierge_experts`, `copilot`, `copilot_actions` |
| Leitura e testes | admin: Certificado Digital, dashboards, Sessões, Chat de Testes, Ações do Copilot | Observação |
| Controle Copilot | aida-front `/supervisor/copilot-control` → aida-back `POST /supervisor/flag` → `ai_flag` | Autopilot/copilot/actions/resposta automática por atendente |
| Comunicações, horários, blocklist | aida-front `/supervisor/*` | Avisos e horários do **aida-back** (flows AIDA e BANK; o flow EXPERTS do Concierge fica de fora) |
| Sem tela | código e env do canais-adk (repo `pipeline`) | Prompts, `PLATFORM_ACTIONS_DISABLED`, `CANCEL_NF_*`, `CD_SKILL_*`, grupos de transbordo, horário da fila expressa de CD (seg–sex 09:00–17:30) |

Armadilha: há **dois cadastros de liberação do copilot** que não se sincronizam (`ai_flag` pelo aida-front e `copilot_flags` pelo admin).

## Flags principais

- **ConfigCat (aida-back)**: `canais_adk_mode` (copilot Experts no canais-adk, avaliado por CNPJ/`is_experts`/`assignee_email` e gravado por ticket), `adk_mode`, `ativacao_adk_mode`, `emissao_notas_adk_mode`, `copilot_gerar_sugestao`, `concierge_automatic_sending_pause_minutes`, `disparo_automatico_canais_adk_endpoint_habilitado`, `aviso_*`.
- **ConfigCat (zendesk-agents)**: `ALLOW_CUSTOMER_SUMMARY`, `SESSAO_AGUARDA_DEVOLUTIVA`.
- **Ultimate**: `rollout_exp_remoc_menu`, `FLAGS_V2` (de `flags_empresas_v2`).
- **canais-adk**: só variáveis de ambiente (valor exato `'true'`); não usa ConfigCat.
- **Por atendente (Firestore)**: `ai_flag.{type,actions,resposta_automatica}` (aida-jarvis), `copilot_flags` (CRM).

## Linha do tempo (Jira)

- abr–jun/2024: Concierge da AIDA no aida-back (`PRD-82583`).
- mai/2025: copilot para Experts (`PRD-114330`, `PRD-114331`) e app Concierge liberado (`PRD-115317`).
- 20/06/2025: épico Concierge Experts (`PRD-117320`); ago/2025 envio automático no copilot (`PRD-122785`).
- out/2025–jan/2026: Triagem Inteligente (`PRD-129330`), ações do copilot de NF (`PRD-132126`, `PRD-132689`, `PRD-132690`). Copilot actions criado pelo Glener em 13/11/2025 (zendesk-agents `0ffc6ae`).
- fev–jul/2026: copilot actions por agente (`PRD-140429`), copilot com knowledge book (`PRD-160826`).
- ago/2026: geração do copilot Experts migra para o canais-adk (aida-back `ffcb8517b`, flag `canais_adk_mode`).
- set/2026: menu da Ultimate removido para Experts com a flag (`PRD-166752`, `PRD-167446`, `PRD-168631`).
- out–dez/2026: subagente de CD (`PRD-171284`, serviço `PRD-172779`), cancelar NFS-e (`PRD-173516`), "Uma NF nacional" (`PRD-176464`), retorno de ativo de guias (`PRD-177380`), transbordo fora do horário para o Corujão (`PRD-180726`), Copibook em dois níveis (`PRD-182072`). Em aberto: aviso de procuração e-CAC ([PRD-179479](https://contabilizeicontabilidade.atlassian.net/browse/PRD-179479), proposta em [[proposta-procuracao-prd-179479]]).

## Links

- Repos: `gitlab.com/ctbz/experts/atendimento-canais/{canais-adk,zendesk-agents,bots-api,canais-certificado-digital,atendimento-canais-admin,canais-knowledge-book-tech}`, `gitlab.com/ctbz/atendimento/geral/{zendeskapp-concierge,atendimento-zendesk}`, `gitlab.com/ctbz/inteligencia-artificial/atendimento/{aida-back,aida-front}`, `gitlab.com/ctbz/experts/backend/experts-nfs`, `gitlab.com/ctbz/experts/geral/ultimate-as-a-code`.
- Docs no código: `canais-adk/docs/concierge-experts.md`, `zendesk-agents/docs/{copilot-recalculo-guia,nf-devolutiva-sessao,mastra}.md`. Knowledge book do time: `canais-knowledge-book-tech` (útil, mas diverge do código em vários pontos: ver notas dos repos).
- POC da triagem: https://outline.ctbz.com.br/doc/poc-triagem-inteligente-UTx1HGPgN3

## Achados de segurança e bugs (14/12/2026, não corrigidos)

- BFF: `ALL zendeskapps/concierge/actions/experts-nfs/*` repassa qualquer verbo/caminho ao experts-nfs com a identidade do BFF, e o `ZendeskAppsGuard` não confere a assinatura do JWT (confia no Kong) ([[concierge-atendimento-zendesk]]).
- App: loga o JWT/token do usuário e faz `postMessage(..., '*')` ([[visao-geral-zendeskapp-concierge]]).
- canais-adk: `docs/bruno/environments/prd - Copy.bru` versionado com token literal; segredo injetado como `ATEND_ZENDESK_KEY` em dev, mas o código lê `ATEND_ZENDESK_API_KEY` ([[armadilhas-canais-adk]]).
- App: `normalizeEligibility` lê `data.endereco` em vez de `data.data.endereco`, desligando a regra de IM de São Paulo (a confirmar em dev).
