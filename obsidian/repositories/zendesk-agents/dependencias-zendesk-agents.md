---
name: dependencias-zendesk-agents
description: "Dependências do zendesk-agents: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - zendesk-agents
repositorio: zendesk-agents
---

# Dependências do zendesk-agents

O que o `zendesk-agents` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

Confirmado em 2026-12-14 sobre `master` @ `6322301` do clone atual (`~/repositories/ctbz_experts_atendimento-canais_zendesk-agents`). O levantamento automático abaixo ainda é o de 2026-11-19, gerado sobre o clone antigo (`~/repositories/zendesk-agents`, `f4a9563`): regenerar com a skill apontando para o clone atual. Fluxos em [[visao-geral-zendesk-agents]] e [[copilot-actions]].

## Consome

### Repositórios internos

- `canais-adk`: `POST /apps/{agentId}/users/{userId}/sessions/{sessionId}` (cria sessão com o state), `DELETE` da mesma rota, `POST /v2/agents/{agentId}` (multipart `text` + `files`, resposta em texto/JSON), `POST /v1/agents/{agentId}`, `POST/DELETE .../sessions/{sessionId}/nf-devolutiva/{arquivo,pendente}` para os agentes `concierge_experts`, `copilot_actions_agent`, `copilot_consultor`, `customer_summary`, `notas_fiscais_v3_nacional`, `notas_fiscais_v3_exterior`, `notas_fiscais_massivo_v1` — por `src/modules/contabilizei-agents/base-agents.service.ts`, `canais-adk.service.ts` (`CANAIS_ADK_URL`) e a lista `CANAIS_ADK_AGENTS` em `agents-service.router.ts` ([[copilot-actions]], [[visao-geral-zendesk-agents]])
- `canais-adk`: proxy autenticado `ALL /proxy/canais-adk/*` repassado ao canais-adk — por `src/modules/proxy/canais-adk/canais-adk-proxy.service.ts`
- `canais-adk`: contrato da resposta dos agentes do WhatsApp (array de envelopes `MESSAGE` / `ACTION` `TICKET_UPDATE`·`TICKET_CLOSE`·`TRANSFER_PENDING`, grupos `ASSESSORIA_EXPERTS`, `FATURAMENTO_EXPERTS`, `FATURAMENTO_ALTO_VOLUME_EXPERTS`, `OUVIDORIA`) e da resposta do `copilot_actions_agent` (lista de `{action, args, error, reason, reason_id, partial_action}`) — por `src/modules/agents/whatsapp/agent/agent-envelope.ts` e `src/modules/copilot/dtos/copilot-actions-mcp.dto.ts`
- `contabilizei-agents` (legado, pelo Kong `API_GATEWAY_URL` + `/contabilizei-agents`, `API_KEY_CONTABILIZEI_AGENTS`): mesmos endpoints de sessão e `v2/agents` para `experts_nfs_agent`, `experts_nfs_exterior_agent`, `experts_triagem_agent`, `notas_fiscais_v2_*` (grupos NF IA [EXPERTS]/[BP]/Triagem) — por `src/modules/contabilizei-agents/contabilizei-agents.service.ts`
- `experts-nfs`: `POST /v3/emissor/emitir` (origens `COPILOT_ACTIONS` e `COPILOT_ACTIONS_MASSIVO`), `POST /v3/emissor/cancelamento`, `POST /v3/emissor/cancelamento/{idNota}/atendimento-encerrado`, `GET /v3/notas-fiscais/atendimento/{cnpj}/{id}/documento`, `POST /v3/lotes-massivos`, `GET /v3/lotes-massivos/{cnpj}/id/{id}`, `GET /v3/notas-fiscais/atendimento/{cnpj}/lote-massivo/{idLote}`, `GET /v3/notas-fiscais/atendimento/origem/{origemId}`, `POST /v1/notas-recorrentes`, `PUT /v1/notas-recorrentes/base/{idNota}`, `GET /v3/empresa/{cnpj}/elegibilidade` — por `src/infra/clients/experts-nfs.client.ts` ([[copilot-actions]])
- `experts-nfs`: tópico `experts-nfs.bcast.nfs.result` (experts), atributo `origem`, payload `ConciergeAcknowledgeNfDTO` — por `src/consumers/copilot/acknowledge-nf.consumer.ts` (`origem` `COPILOT_ACTIONS`/`WHATSAPP_IA_V3`) e `acknowledge-nf-massivo.consumer.ts` (`COPILOT_ACTIONS_MASSIVO`)
- `experts-nfs`: tópico `experts-nfs.bcast.cancelamento.result` (experts), `origem=COPILOT_ACTIONS`, payload `CancelamentoDesfechoDTO` (`origemId` = ticket, `metadata.actionId`, `idNota`, `status` `CANCELADA`/`RECUSADA`) — por `src/consumers/copilot/cancelamento-desfecho.consumer.ts`; e o recusado do Concierge por `src/consumers/agents/cancelamento-nf/cancelamento-recusado.consumer.ts`
- `aida-classifier`: tópico `aida-classifier-classification-event` (aida), atributo `category` (filtro `NOTA FISCAL`), payload `{ticket_id, conversation_id, question}` — por `src/consumers/copilot/handle-classification-actions.consumer.ts` ([[copilot-actions]])
- `atendimento-zendesk`: tópicos `atendimento-zendesk-enviar-mensagem-sunshine`, `atendimento-zendesk-atualizar-ticket`, `atendimento-zendesk-enviar-arquivo-ticket`, `atendimento-zendesk-criar-ticket` (crm), que ele aplica no Zendesk — por `src/modules/messages/service/send-message-sunshine.service.ts`, `src/modules/tickets/service/update-ticket.mixin.ts`, `src/modules/platform-actions/actions/impostos/recalculo/recalculo-ticket-off.service.ts`
- `atendimento-zendesk`: HTTP pelo Kong (`/zendesk`, `API_KEY_ATENDIMENTO_ZENDESK`) para digitação do WhatsApp, hospedar anexo e solicitantes do ticket — por `src/infra/clients/atendimento-zendesk.client.ts`
- `bots-api`: cadastro da empresa (plano, regime, endereço), status de horário `EXPERTS` e warmup — por `src/infra/clients/bots-api.client.ts`, `src/modules/ai-agent/human-group.resolver.ts`
- `aida-back`: funções da AIDA como tools do Mastra (`TOKEN_AIDA_BACK`) — por `src/modules/mastra-tools/aida/aida-back-functions.client.ts`. Não é usado pelo copilot de ações.
- `file-transcriber`: tópico `file-transcriber.bcast.transcription` (aida) — por `src/consumers/ai-agent/transcription-result.consumer.ts`
- `canais-certificado-digital`: tópicos `canais-certificado-digital.bcast.webview.link-gerado`, `.webview.senha-enviada`, `.pedido.status-alterado` (canais) — por `src/consumers/agents/certificado-digital/`
- `survey-service`: tópico `survey-service.bcast.csat-response` (canais) — por `src/modules/agents/agents-control/agents-control-on-csat-response.worker.ts`
- `contabilizei-guias` (impostos): consultas e `impostos_solicitar_recalculo_guia` (`GUIAS_AUTH_TOKEN`) — por `src/infra/clients/guias/` e `src/modules/platform-actions/actions/impostos/`

### Libs internas

- `@contabilizei-private/zezu-core` / `zezu-workers` (DI e workers Pub/Sub/BullMQ), `event-workers`, `fastify-healthz`, `fastify-instrumentation`, `fastify-logging`, `pino-logger`, `telemetry` — `package.json`, publicadas por `js-libraries`

### Infra GCP

- Pub/Sub: subscriptions da [[visao-geral-zendesk-agents#Pub/Sub|tabela da visão geral]] (`src/infra/google-cloud/pubsub/subs.ts`, terraform em `terraform/{dev,prd}`); tópicos externos em `topics.ts`
- GCS: bucket `ctbz-zendesk-agents-mastra-workspaces-{dev,prd}` (workspaces do Mastra) — `terraform/*/storage.mastra-workspaces.tf`
- Vertex AI (Mastra, `MASTRA_MODEL`, `VERTEX_*`)

### Bancos e dados

- Firestore CRM `(default)`: `copilot_actions`, `copilot_warnings`, `consultor_copybook`, `copilot_flags` (escrita) — `src/infra/google-cloud/firestore/crm/`
- Firestore CRM banco `zendesk-agents`: `agents-sessions`, `agents-messages`, `agents-events` — `src/infra/google-cloud/firestore/zendesk-agents/`
- Firestore AIDA `aida-jarvis` (leitura, dono aida-back/AIDA): `ai_flag`, `zendesk_message`, `zendesk_ticket`, `zendesk_controle_ticket`; `aida-memoria`: `memoria_entidade` — `src/infra/google-cloud/firestore/aida/`
- Postgres (`DATABASE_URL`, drizzle, `migrations/`): tabela `platform_actions` e schema do Mastra
- Redis: sessões, filas BullMQ, locks, cache das flags, canal `SESSION_EXECUTION_ABORT_CHANNEL`
- BigQuery: `contabilizei-data.contabilizei_agents_raw.agent_latency` (via subscription BigQuery do tópico `zendesk-agents.bcast.etl.agent-latency-results`)

### Terceiros

- ConfigCat (`CONFIGCAT_SDK_KEY`): `ALLOW_CUSTOMER_SUMMARY`, `SESSAO_AGUARDA_DEVOLUTIVA`
- Google Chat (`GCHAT_ALERTS_WEBHOOK`), Keycloak (`KC_SECRET`), Jira (links de busca nos comentários)

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

- `zendeskapp-concierge`: Firestore CRM `copilot_actions` (documento por ticket, campos `actions[]`, `session_*`, `state`, `trigger`), `copilot_warnings` e `consultor_copybook`, lidos direto — por `src/javascripts/view/app-container.jsx` e `src/javascripts/modules/consultor/carregarConversaConsultor.js` ([[copilot-actions]])
- `zendeskapp-concierge` (via BFF `atendimento-zendesk`): `POST /copilot/actions`, `POST /copilot/actions/session` (422 = manter "Verificar Sessão"), `GET /copilot/actions/recalculo-guia/*`, `GET /copilot/consultor/acesso`, `POST /copilot/consultor/messages` — por `src/javascripts/services/concierge-actions.service.js`
- `atendimento-zendesk` (BFF): `POST /copilot/actions`, `POST /copilot/actions/session`, `GET /copilot/actions/recalculo-guia/{guias,datas,simulacao}`, `POST /copilot/consultor/messages`, com `x-ctbz-api-gateway-token` — por `src/infra/clients/zendesk-agents/zendesk-agents.client.ts` (controllers `src/domain/zendeskapps/concierge/actions` e `.../consultor`)
- `atendimento-canais-admin`: `/admin/platform-actions`, `/:id`, `/catalog`, `/recalculo/indicadores`, `/recalculo/itens`, `/proxy/canais-adk/*` e `/mastra/*` (via `/api/proxy/zendesk-agents/...`); lê também `copilot_actions` no Firestore para o dashboard (`src/lib/firestore/copilot_actions/`) — por `src/routes/bots/agents/-platformActions.ts`, `src/server/clients/zendesk-agents/zendesk-agents-recalculo.api.ts`, `src/routes/bots/agents/-useAgentChat.ts`, `src/routes/copilot-actions/`
- `canais-adk`: servidor MCP `/mcp/platform-actions` (`ZENDESK_AGENTS_URL`) — por `src/domain/mcp/zendesk-agents/index.ts`
- `experts-nfs`: recebe as emissões com `origem=COPILOT_ACTIONS`/`COPILOT_ACTIONS_MASSIVO` e `metadata.{ticket_id, action_id, origemId}`, e devolve o resultado pelo tópico com o mesmo atributo `origem` (contrato acoplado ao filtro das subscriptions)

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-11-19 sobre `master` @ `f4a9563` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

- `canais-adk` (59×): `.env.example:29`, `src/modules/agents/whatsapp/agent/agent-envelope.ts:51`, `src/modules/contabilizei-agents/index.ts:3`
- `experts-nfs` (31×): `src/consumers/copilot/acknowledge-nf.consumer.ts:6`, `src/infra/clients/experts-nfs.client.ts:5`, `src/infra/clients/experts-nfs/emitir.dto.ts:1`
- `contabilizei-agents` (13×): `src/infra/google-cloud/pubsub/topics.ts:12`, `src/modules/agents/orchestration/usecase/agent-runner/base-agent-runner.strategy.ts:10`, `src/modules/ai-agent/metrics.service.ts:26`
- `file-transcriber` (12×): `src/consumers/ai-agent/transcription-result.consumer.ts:7`, `src/consumers/file-transcriber/file-transcription.worker.ts:4`, `src/consumers/index.ts:4`
- `aida-back` (6×): `src/infra/config/dev.ts:110`, `src/infra/config/prod.ts:111`, `src/infra/google-cloud/firestore/aida/ai-flag.dao.ts:3`
- `experts-service` (5×): `src/infra/auth/keycloak.ts:19`, `src/infra/google-cloud/pubsub/topics.ts:11`, `src/modules/csat/csat-response.dto.ts:3`
- `bots-api` (5×): `src/infra/clients/bots-api.client.ts:12`, `src/infra/clients/index.ts:4`, `src/modules/agents/agent-warmup.service.ts:2`
- `mcp-notas-fiscais` (4×): `src/infra/clients/index.ts:3`, `src/infra/clients/mcp-notas-fiscais.client.ts:11`, `src/infra/clients/mcp-notas-fiscais.client.spec.ts:2`
- `atendimento-zendesk` (3×): `src/infra/google-cloud/pubsub/topics.ts:7`, `src/modules/messages/service/send-message-sunshine.service.spec.ts:34`
- `aida-classifier` (1×): `src/infra/google-cloud/pubsub/topics.ts:9`
- Configuração, CI e documentação citadas: `vault-roleset`

### Repositórios que citam este

- `atendimento-canais-admin` (159×): `src/lib/firebase/firebase.ts:31`, `src/lib/mastra/connection.ts:3`, `src/lib/utils.ts:87`
- `canais-adk` (113×): `.env.example:94`, `src/application/agents/concierge-experts/certificado-digital/fila-expressa.ts:155`, `src/application/agents/concierge-experts/certificado-digital/lembrete-webview.ts:11`
- `atendimento-zendesk` (44×): `.config.json:268`, `environments/_deprecated/config-dev.json:349`, `environments/_deprecated/config-local.json:347`
- `survey-service` (21×): `src/modules/csat/csat-response-state.worker.ts:33`, `terraform/dev/pubsub.tf:1`, `terraform/prd/pubsub.tf:1`
- `canais-certificado-digital` (18×): `src/certificado-digital/acompanhamento/acompanhamento.client.ts:40`, `src/certificado-digital/acompanhamento/status-alterado.client.ts:7`, `src/certificado-digital/emissao/aviso-webview/aviso-webview.client.ts:26`
- `zendeskapp-concierge` (17×): `src/javascripts/contexts/session-emissor.js:4`, `src/javascripts/modules/common/acoes/acao/detalhes/Detalhes.jsx:139`, `src/javascripts/modules/common/acoes/actionErrorMessage.js:4`
- `bots-api` (15×): `src/domain/ultimateai/notasfiscais/usecase/warmup.usecase.ts:67`, `src/domain/zendesk/encerramento/services/failover.service.ts:4`, `src/domain/zendesk/encerramento/usecase/ia-inference/ticket-reopening.helper.ts:6`
- `experts-nfs` (10×): `src/modules/v3/emissor/copilot-massivo/constants/copilot-massivo.ts:7`, `src/modules/v3/emissor/copilot-massivo/usecases/ack/copilot-massivo-ack.usecase.ts:35`, `docs/bruno/v3/emissor/copilot-massivo/callback-from-pubsub.bru:27`
- Configuração, CI e documentação que citam este (gateway, configmaps, roles, diagramas, coleções): `atalhos`, `cnpj-alfanumerico`, `ide-bahcode`, `k8s-configmap`, `kong-config`, `pipeline`

### No grafo manual ([[grafo-chamadas-canais]])

- Consome: `canais-adk`, `aida-back`, `bots-api`, `experts-nfs`, `contabilizei-agents`
- Consumido por: `atendimento-canais-admin`, `atendimento-zendesk` (actions, chat do consultor)

### Libs internas

- `@contabilizei-private/event-workers` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/fastify-healthz` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/fastify-instrumentation` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/fastify-logging` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/pino-logger` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/telemetry` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/zezu-core` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/zezu-workers` (`package.json`) — publicada por `js-libraries`

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

- **Tópico**: `aida-classifier-classification-event`, `atendimento-zendesk-atualizar-ticket`, `atendimento-zendesk-enviar-mensagem-sunshine`, `contabilizei-agents.bcast.metrics`, `experts-nfs.bcast.nfs.result`, `experts-service.bcast.csat-response`, `file-transcriber.bcast.transcription`, `test-topic`, `zendesk-agents.bcast.etl.agent-latency-results`, `zendesk-atualizar-ticket`, `zendesk-webhooks-conversations`, `zendesk-webhooks-tickets`
- **Subscription**: `subscription-name`, `zendesk-agents.sub.bq.agent-latency-results`, `zendesk-agents.sub.conversations`, `zendesk-agents.sub.etl.agent-latency`, `zendesk-agents.sub.file-transcriber-result`, `zendesk-agents.sub.tickets`, `zendesk-agents.sub.v1.agents-control.on-csat-response`, `zendesk-agents.sub.v1.agents-control.on-metrics`, `zendesk-agents.sub.v1.agents-control.on-ticket-update`, `zendesk-agents.sub.v1.concierge-acknowledge-nf`, `zendesk-agents.sub.v1.copilot-actions`, `zendesk-agents.sub.v1.copilot-actions.dictionary-on-message`, `zendesk-agents.sub.v1.copilot-actions.on-ticket-update`, `zendesk-agents.sub.v1.customer-summary.on-ticket-update`, `zendesk-webhooks-tickets`
- **Cloud Run / function**: `bots-api`, `contabilizei-agents`, `experts-nfs`, `file-transcriber`

### Bancos e dados

- Firestore: `@google-cloud/firestore`
- Postgres: `pg`
- Pub/Sub: `@google-cloud/pubsub`
- Redis: `ioredis`
- SQL (query builder/ORM): `drizzle-orm`
- Tabelas/datasets do BigQuery citados: `contabilizei-data.contabilizei_agents_raw.agent_latency`

### Terceiros

- Google Chat: `chat.googleapis.com` em `src/modules/gchat-alerts/gchat-alerts.service.spec.ts:4`
- Jira / Confluence: `contabilizeicontabilidade.atlassian.net` em `src/infra/config/prod.ts:19`, `ctbz-experimentos.atlassian.net` em `src/infra/config/dev.ts:17`
- Zendesk: `contabilizei.zendesk.com` em `src/modules/gchat-alerts/gchat-alerts.service.spec.ts:61`

<!-- deps:auto:fim -->
