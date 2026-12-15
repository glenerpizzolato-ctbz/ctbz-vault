---
name: visao-geral-zendesk-agents
description: "zendesk-agents: o que faz, onde roda (GKE crm-dev/crm-prd), rotas HTTP, consumers Pub/Sub, Firestore, como a mensagem do cliente chega, como decide o agente (Concierge no canais-adk, agentes de NF legados, copilot) pelo grupo do Zendesk e como devolve a resposta (envelopes MESSAGE/ACTION)"
metadata:
  type: reference
tags:
  - zendesk-agents
  - concierge
  - copilot
  - arquitetura
repositorio: zendesk-agents
retrato: "master 6322301 (2026-12-14), clone ~/repositories/ctbz_experts_atendimento-canais_zendesk-agents"
---

# Visão geral do zendesk-agents

Retrato de 2026-12-14, `master` @ `6322301` (versão `0.0.422`). Caminhos relativos à raiz do clone `~/repositories/ctbz_experts_atendimento-canais_zendesk-agents`. Notas irmãs: [[copilot-actions]] (o copilot de ações em profundidade), [[rodar-e-testar-zendesk-agents]], [[armadilhas-zendesk-agents]], [[dependencias-zendesk-agents]]. Contexto do ecossistema: [[ecossistema-concierge]] e [[planos-e-funcionalidades]].

## O que é

Serviço Node 22 / TypeScript (Fastify 5 + `zezu-core`/awilix para DI, `zezu-workers` para workers, BullMQ + Redis, Firestore, Pub/Sub, Postgres via drizzle, Mastra) que faz a ponte entre o Zendesk (Sunshine Conversations/WhatsApp e webhooks de ticket) e os agentes de IA. Na prática ele é o **orquestrador**: recebe os eventos do ticket e as mensagens do cliente pelo Pub/Sub, cria e mantém a sessão do agente certo, chama o agente (quase todos no `canais-adk`), interpreta a resposta e aplica no Zendesk (mensagem ao cliente, comentário interno, transferência de grupo, fechamento). Além disso:

- **Copilot de ações** (Central de Ações do `zendeskapp-concierge`): sugere ações (emitir/cancelar/PDF de nota) ao assessor humano e as executa quando ele aprova. Ver [[copilot-actions]].
- **Copilot consultor**: chat do assessor com o agente `copilot_consultor` (canais-adk), rotas `/copilot/consultor/*`, resposta gravada no Firestore `consultor_copybook`.
- **Platform actions**: servidor MCP em `/mcp/platform-actions` que o `canais-adk` usa para executar ações de plataforma (certificado digital, impostos/recálculo de guia, banking), com cada chamada gravada na tabela Postgres `platform_actions` (`docs/platform-actions.md`).
- **Mastra em processo** (`/mastra/*`, `docs/mastra.md`): runtime de agentes dentro do serviço, chamado só pelo `atendimento-canais-admin` via Kong. Agentes publicados no Mastra com grupo do Zendesk entram na tabela de roteamento dinamicamente.
- **Proxy do canais-adk** (`/proxy/canais-adk/*`): o `atendimento-canais-admin` fala com o canais-adk através daqui.
- Customer summary, CSAT, métricas de latência (ETL para BigQuery), certificado digital (avisos da webview), devolutiva de NF, transcrição de áudio (file-transcriber).

O projeto GitLab é `ctbz/experts/atendimento-canais/zendesk-agents`. Até 2026-09 ele ficava em `ctbz/atendimento/geral/zendesk-agents`; o clone antigo `~/repositories/zendesk-agents` aponta para esse remoto velho e parou em `f4a9563` (2026-09-02): **não usar como fonte**.

## Onde roda

- **GKE**, workload `zendesk-agents`, namespace `crm-dev` no `contabilizei-private-cluster-dev-01` e `crm-prd` no `contabilizei-private-cluster-prod-01` (catálogo [[gke-workloads]]). Cluster privado: precisa de VPN para `kubectl`.
- **CI/CD**: só o componente compartilhado `ctbz/devops/recursos/pipeline/ci-cd` (`.gitlab-ci.yml`); o bump de versão no `package.json` é commit automático `[skip ci]`. Dockerfile na raiz; `start` = `node --import tsx --require ./telemetry.cjs ./src/index.ts`.
- **Kong**: `https://api-dev.contabilizei.com.br/zendesk-agents` (dev) e `https://api.contabilizei.com.br/zendesk-agents` (prd), header `x-ctbz-api-gateway-token` (coleção Bruno `docs/bruno`).
- **Ambiente** decidido por `GCLOUD_PROJECT`: `contabilizei-crm` = prd (`src/utils/env/env.util.ts` `isPrd()`), qualquer outro = dev (`src/infra/config/dev.ts`). Projetos usados (`src/infra/config/prod.ts`): CRM `contabilizei-crm` / `contabilizei-crm-dev`, AIDA `aida-prd` / `aida-stg`, Experts `contabilizei-experts-prd` / `-dev`, Canais `atendimento-canais-prd` / `-dev`.
- **Terraform** (`terraform/dev`, `terraform/prd`): subscriptions Pub/Sub (uma por arquivo `pubsub.<dominio>.tf`) e o bucket de workspaces do Mastra. Regra do `AGENTS.md`: subscription nova em `subs.ts` exige o recurso nos dois ambientes.

## Rotas HTTP

| Rota | Quem chama | Para quê | Arquivo |
| --- | --- | --- | --- |
| `POST /copilot/actions` | app concierge via BFF `atendimento-zendesk` | executar/recusar ação do copilot, ação manual, envelope de lote | `src/modules/copilot/routes/actions.route.ts` |
| `POST /copilot/actions/session` | app via BFF ("Verificar Sessão") | criar a sessão de ações do ticket (gatilho MANUAL) | idem |
| `GET /copilot/actions/recalculo-guia/{guias,datas,simulacao}?ticket_id=` | app via BFF | consultas do fluxo de recálculo de guia | `src/modules/copilot/routes/recalculo-guia.route.ts` |
| `GET /copilot/warnings`, `PATCH /copilot/warnings/:id/close` | app | avisos do copilot (`copilot_warnings`) | `src/modules/copilot/warnings/warnings.route.ts` |
| `GET /copilot/consultor/acesso`, `GET /copilot/consultor/tickets/:ticketId/conversas`, `POST /copilot/consultor/messages` | app via BFF | chat do consultor | `src/modules/copilot/consultor/consultor.route.ts` |
| `GET /admin/copilot-flags`, `PUT /admin/copilot-flags/:email` | admin (novo em 2026-12-14) | liberações do copilot por atendente (`copilot_flags`) | `src/modules/copilot/flags/copilot-flags.route.ts` |
| `ALL /mcp/platform-actions` | agentes do canais-adk | servidor MCP das platform actions | `src/modules/platform-actions/mcp/platform-actions-mcp.route.ts` |
| `GET /admin/platform-actions`, `/:id`, `/catalog`, `/recalculo/indicadores`, `/recalculo/itens` | atendimento-canais-admin | consulta das platform actions | `src/modules/platform-actions/admin/platform-actions-admin.route.ts` |
| `POST /proxy/canais-adk/sessions`, `DELETE /proxy/canais-adk/sessions/:agentId/:userId/:sessionId`, `ALL /proxy/canais-adk/*` | atendimento-canais-admin | proxy autenticado para o canais-adk | `src/modules/proxy/canais-adk/*.route.ts` |
| `POST /agents/sessions/inactivity-sweep` | chamada externa periódica (quem chama não confirmado) | varredura de sessões inativas | `src/modules/agents/agents-control/agents-control.router.ts` |
| `/mastra/*` | atendimento-canais-admin (Kong) | runtime Mastra | `docs/mastra.md` |
| `/healthz` | k8s | health | `@contabilizei-private/fastify-healthz` |

## Pub/Sub

Tópicos em `src/infra/google-cloud/pubsub/topics.ts`, subscriptions em `subs.ts` (as que não estão lá são criadas pelo próprio código com `getSubscription(..., createOpts)`, no projeto do `GCLOUD_PROJECT`).

Consome:

| Subscription | Tópico (projeto) | Worker | Para quê |
| --- | --- | --- | --- |
| `zendesk-agents.sub.tickets` | `zendesk-webhooks-tickets` (crm) | `src/consumers/tickets/tickets.consumer.ts` | evento de ticket → cria/apaga sessão do agente pelo grupo |
| `zendesk-agents.sub.conversations` (canais) | `zendesk-webhooks-conversations` (crm) | `src/consumers/agents/orchestration/on-user-message` | mensagem do cliente → fila da sessão → run do agente |
| `zendesk-agents.sub.v1.copilot-actions` | `aida-classifier-classification-event` (aida), filtro `category="NOTA FISCAL"` | `src/consumers/copilot/handle-classification-actions.consumer.ts` | gatilho AIDA_CLASSIFICATION do copilot (sub criada pelo código, fora do terraform) |
| `zendesk-agents.sub.v1.copilot-actions.dictionary-on-message` | `zendesk-webhooks-conversations` | `src/modules/copilot/workers/copilot-actions-on-message.worker.ts` | gatilho DICTIONARY_MATCH do copilot |
| `zendesk-agents.sub.v1.copilot-actions.on-ticket-update` | `zendesk-webhooks-tickets` | `src/modules/copilot/workers/copilot-actions-on-ticket-update.worker.ts` | ticket OFF (e-mail etc.) e fim da sessão do copilot |
| `zendesk-agents.sub.v1.concierge-acknowledge-nf` | `experts-nfs.bcast.nfs.result` (experts), filtro `origem=COPILOT_ACTIONS OR WHATSAPP_IA_V3` | `src/consumers/copilot/acknowledge-nf.consumer.ts` | resultado da emissão de NF |
| `zendesk-agents.sub.v1.concierge-acknowledge-nf-massivo` | idem, filtro `origem=COPILOT_ACTIONS_MASSIVO` | `acknowledge-nf-massivo.consumer.ts` | resultado por nota do lote massivo |
| `zendesk-agents.sub.v1.copilot-cancelamento-nf-desfecho` | `experts-nfs.bcast.cancelamento.result`, filtro `origem=COPILOT_ACTIONS` | `cancelamento-desfecho.consumer.ts` | desfecho do cancelamento na prefeitura (exactly-once, retenção 7 dias) |
| `zendesk-agents.sub.v1.concierge-cancelamento-nf-recusado` | experts-nfs | `src/consumers/agents/cancelamento-nf` | recusa de cancelamento pedida pelo Concierge |
| `zendesk-agents.sub.v1.agents-control.on-ticket-update` / `.on-metrics` / `zendesk-agents.sub.v2.agents-control.on-csat-response` | tickets / `contabilizei-agents.bcast.metrics` (aida) / `survey-service.bcast.csat-response` (canais) | `src/modules/agents/agents-control` | controle e métricas da sessão, CSAT |
| `zendesk-agents.sub.v1.customer-summary.on-ticket-update` | tickets | `src/modules/customer-summary` | resumo do cliente (flag ConfigCat) |
| `zendesk-agents.sub.v1.cd-link-gerado` / `cd-senha-enviada` / `cd-status-alterado` | `canais-certificado-digital.bcast.*` (canais) | `src/consumers/agents/certificado-digital` | avisos do certificado digital à sessão |
| `zendesk-agents.sub.v1.recalculo-ticket-off-criado` | `zendesk-agents.bcast.v1.recalculo-ticket-off-criado` (canais) | `src/consumers/platform-actions` | ticket OFF de recálculo criado |
| `zendesk-agents.sub.etl.agent-latency` | `contabilizei-agents.bcast.metrics` | `src/consumers/agents/metrics` | ETL de latência → `zendesk-agents.bcast.etl.agent-latency-results` → BigQuery |
| `zendesk-agents.sub.file-transcriber-result` | `file-transcriber.bcast.transcription` (aida) | `src/consumers/ai-agent/transcription-result.consumer.ts` | transcrição de áudio |

Publica: `atendimento-zendesk-enviar-mensagem-sunshine` (mensagem ao cliente, `src/modules/messages/service/send-message-sunshine.service.ts`), `atendimento-zendesk-atualizar-ticket` (comentário interno, tags, grupo, status) e `atendimento-zendesk-enviar-arquivo-ticket` (`src/modules/tickets/service/update-ticket.mixin.ts`), `atendimento-zendesk-criar-ticket` (ticket OFF de recálculo), `zendesk-agents.bcast.v1.recalculo-ticket-off-criado`, `zendesk-agents.bcast.etl.agent-latency-results`. Todos os tópicos `atendimento-zendesk-*` ficam no projeto CRM e quem aplica no Zendesk é o `atendimento-zendesk`.

Além do Pub/Sub, há canal **Redis pub/sub** `SESSION_EXECUTION_ABORT_CHANNEL` (abort de run) e filas BullMQ (`src/infra/bullmq/queue-names.ts`: debounce, run de sessão, dicionário do copilot, digest do lote etc.).

## Firestore

| Banco | Coleção | Uso | DAO |
| --- | --- | --- | --- |
| CRM `(default)` | `copilot_actions` | um documento por ticket com as ações sugeridas/executadas e a sessão; o app escuta direto | `src/infra/google-cloud/firestore/crm/copilot-actions.dao.ts` |
| CRM `(default)` | `copilot_warnings` | avisos do copilot exibidos no app | `copilot-warnings.dao.ts` |
| CRM `(default)` | `consultor_copybook` | mensagens e respostas do chat do consultor | `consultor-copybook.dao.ts` |
| CRM `(default)` | `copilot_flags` | liberações do copilot por atendente (cópia da `ai_flag`, migração em curso) | `copilot-flags.dao.ts` |
| CRM `zendesk-agents` | `agents-sessions`, `agents-messages`, `agents-events` | sessões, mensagens e eventos dos agentes | `src/infra/google-cloud/firestore/zendesk-agents/` |
| AIDA `aida-jarvis` | `ai_flag` | flag `actions` do atendente (habilita o copilot de ações) | `src/infra/google-cloud/firestore/aida/ai-flag.dao.ts` |
| AIDA `aida-jarvis` | `zendesk_message`, `zendesk_ticket`, `zendesk_controle_ticket` | histórico de mensagens e tickets (gravados pela AIDA) | `zendesk-message.dao.ts`, `zendesk-ticket.dao.ts` |
| AIDA `aida-memoria` | `memoria_entidade` | memória do cliente por CNPJ | `memoria-cliente.dao.ts` |

## Como a mensagem do cliente chega e qual agente responde

1. **Ticket entra num grupo**: o webhook de ticket do Zendesk vira `zendesk-webhooks-tickets`. O `TicketsWorker` chama `handleAgent` (`src/modules/ai-agent/usecase/handle-agent.mixin.ts`): só tickets com via `WhatsApp`; ticket fechado/resolvido agenda o delete da sessão; **o grupo do ticket decide o agente** pela tabela `AgentsMapping` (`src/modules/ai-agent/agents.mapping.ts`) mais as rotas dinâmicas dos agentes publicados no Mastra (`agent-routing.ts`). Grupo fora da tabela = nenhum agente (humano).
2. **Sessão**: `ConciergeExperts` e agentes do Mastra usam o `WhatsAppAgentService` (runner genérico do WhatsApp); os demais (NF) o `NotaFiscalAgentService`. A sessão vive no Redis e no Firestore `agents-sessions`, e é criada no backend do agente (`POST /apps/{agentId}/users/{userId}/sessions/{sessionId}`). `sessionId` = `<conversationId>-<ticketId>`.
3. **Mensagem**: `zendesk-webhooks-conversations` → `zendesk-agents.sub.conversations` → `OnUserMessage` (`src/modules/agents/orchestration/usecase/on-user-message/index.ts`) enfileira no Redis (`session-messages:<sessionId>`), com debounce e lock, e agenda o run (BullMQ). O `AgentRunnerPicker` (`agent-strategy.picker.ts`) escolhe o runner: `copilot_actions_agent` → `CopilotActionsRunner`; `concierge_experts` ou agente do Mastra → `WhatsAppAgentRunner`; o resto → `NotaFiscalAgentRunner`.
4. **Qual backend responde**: `AgentsServiceRouter` (`src/modules/contabilizei-agents/agents-service.router.ts`): primeiro Mastra (lista `MIGRATED_TO_MASTRA`, hoje vazia, ou agente roteado pelo Mastra); depois **canais-adk** para `CANAIS_ADK_AGENTS` = `notas_fiscais_v3_nacional`, `notas_fiscais_v3_exterior`, `notas_fiscais_massivo_v1`, `copilot_actions_agent`, `concierge_experts`, `customer_summary`, `copilot_consultor` (`CANAIS_ADK_URL`, `POST /v2/agents/{agentId}` multipart); qualquer outro id vai para o **contabilizei-agents** legado pelo Kong (`API_GATEWAY_URL` + `/contabilizei-agents`, chave `API_KEY_CONTABILIZEI_AGENTS`).
5. **Resposta**: o `WhatsAppAgentRunner` exige JSON (`src/modules/agents/whatsapp/agent/agent-envelope.ts`): array de envelopes `MESSAGE` (conteúdo Sunshine: text/image/file/template; `file` com `filename` vira documento do WhatsApp) e `ACTION` (`TICKET_UPDATE` com `group` ∈ `ASSESSORIA_EXPERTS`, `FATURAMENTO_EXPERTS`, `FATURAMENTO_ALTO_VOLUME_EXPERTS`, `OUVIDORIA`, `reason`, `description`, `tags`; `TICKET_CLOSE`; `TRANSFER_PENDING`), ou um objeto Sunshine solto. Texto puro é bloqueado e o agente recebe uma mensagem corretiva e roda de novo. Mensagem sai por `atendimento-zendesk-enviar-mensagem-sunshine`; transferência/fechamento por `atendimento-zendesk-atualizar-ticket`.

**O zendesk-agents não decide pelo plano do cliente.** A decisão é o grupo do Zendesk em que o ticket cai, que é definido antes (bot/Ultimate, triggers e `atendimento-zendesk`). Tabela fixa (prd, `src/infra/config/prod.ts`):

| Grupo Zendesk (prd) | Agente | Backend | Grupo humano de fallback |
| --- | --- | --- | --- |
| `Concierge Experts [EXPERTS]` (29190745372444; dev 29041744154012) | `concierge_experts` | canais-adk | `Assessores/Hubs [Experts]` |
| `Nota Fiscal IA [Experts] (V3) • Nacional` / `• Exterior` | `notas_fiscais_v3_nacional` / `_exterior` | canais-adk | Assessores/Hubs |
| `Nota Fiscal IA [Experts] (V1) • Massivo` | `notas_fiscais_massivo_v1` | canais-adk | Faturamento [Experts] |
| `Nota Fiscal IA [EXPERTS]`, `... Drop [EXPERTS]`, `... Exterior [EXPERTS]` | `experts_nfs_agent` / `experts_nfs_exterior_agent` | contabilizei-agents (legado) | Faturamento [Experts] |
| `Nota Fiscal IA [BP]` (20927205179804) | `experts_nfs_agent` | contabilizei-agents (legado) | `Notas Fiscais [WhatsApp] [BP]` |
| `Triagem IA [Experts]` | `experts_triagem_agent` | contabilizei-agents (legado) | Assessores/Hubs |
| `Nota Fiscal IA [Experts] (V2) • Nacional/Exterior` | `notas_fiscais_v2_*` | contabilizei-agents (legado) | Assessores/Hubs |

O plano só aparece em dois lugares: o retorno da NF (`acknowledge-nf-action.hook.ts`: plano sem "EXPERT" e sem link da nota recebe comentário de orientação manual) e o estado da sessão (`user_plano`, do cadastro da empresa no bots-api com fallback no plano da organização do ticket, `src/modules/agents/hydrate-session.service.ts`) que o agente lê. O copilot de ações não filtra plano: vale para qualquer ticket cujo responsável tenha a flag (ver [[copilot-actions]]).

## Flags e variáveis

- **ConfigCat** (`CONFIGCAT_SDK_KEY`; vazia = todas as flags `false` com warn): `ALLOW_CUSTOMER_SUMMARY` (`src/infra/feature-flag/feature-flag.constants.ts`) e `SESSAO_AGUARDA_DEVOLUTIVA` (`src/modules/nf-devolutiva/nf-devolutiva.constants.ts`).
- **Flags do Firestore por atendente**: `ai_flag.actions` (AIDA) habilita o copilot de ações; `consultor`/`consultor_admin` habilitam o consultor (desde 2026-12-14 lidos da `copilot_flags` do CRM).
- **Env** (`.env.example`; segredos no Passbolt `CRM • dotenvs local`): `GCLOUD_PROJECT`, `PUBSUB_ENDPOINT` (emulador), `DATABASE_URL`, `DATABASE_POOL_MAX`, `REDIS_HOST`, `API_GATEWAY_URL`, `API_KEY_BOTS_API`, `API_KEY_MCP_NOTAS_FISCAIS`, `API_KEY_CONTABILIZEI_AGENTS`, `API_KEY_ATENDIMENTO_ZENDESK`, `API_KEY_EXPERTS_SERVICE`, `CANAIS_ADK_URL`, `TOKEN_AIDA_BACK` (tools da AIDA no Mastra), `GUIAS_AUTH_TOKEN`, `KC_SECRET`, `EXPERTS_NFS_URL` (override), `MASTRA_*`, `VERTEX_*`, `GCHAT_ALERTS_WEBHOOK`, `NF_DEVOLUTIVA_SESSAO_ENABLED`, `NF_DEVOLUTIVA_MASTRA_ENABLED`, `CD_HSM_STATUS_ENABLED`, `KNOWLEDGE_BOOK_RG_PATH`, `PORT` (3000), `LOG_LEVEL`, `NODE_ENV`.
- Parâmetros fixos no config (`src/infra/config/{dev,prod}.ts`): categorias do copilot (`['NOTA FISCAL']`), debounce do copilot (`quietMs` 12 s, `maxWaitMs` 60 s), timeouts de ticket (prd 3 h, dev 15 min), prazo de entrega de NF, transferência pendente, ids de grupos.

## Knowledge book x código

O knowledge book do time (`~/repositories/canais-knowledge-book-tech`, `fichas/ctbz_experts_atendimento-canais_zendesk-agents.md` e `knowledge-base/zendesk-agents/`) é útil para as regras de review, mas diverge do `master` em alguns pontos (vale o código):

- A ficha diz que os tópicos Pub/Sub publicados "não aparecem" e que as rotas exatas são desconhecidas; estão listados acima.
- A ficha cita rotas `GET /scoped` e `GET /` das platform actions; no código são `/admin/platform-actions`, `/:id`, `/catalog`, `/recalculo/indicadores` e `/recalculo/itens`.
- A ficha trata `session-execution-abort` como subscription; é um canal Redis pub/sub, não Pub/Sub.
- `knowledge-base/zendesk-agents/copilot-jira-criacao-card.md` descreve o módulo `copilot/jira`, a ação `criar_jira` e `config/copilot-jira-whitelist.json`: **não existem no `master`**, só na branch `origin/001-jira-agnostico-copilot-actions` (Matheus Leite, 2026-12-10/11). O mesmo vale para `TicketingServiceClient` e `PlataformaCrmWebClient` citados em `copilot-hooks-execucao.md`.
- O `AGENTS.md` do repo pede 100% de cobertura no que muda, mas o `vitest.config.ts` trava em 90%; e pede `npm run format`, script que não existe no `package.json`.
