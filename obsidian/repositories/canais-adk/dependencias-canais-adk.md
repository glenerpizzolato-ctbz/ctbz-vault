---
name: dependencias-canais-adk
description: "Dependências do canais-adk: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - canais-adk
repositorio: canais-adk
---

# Dependências do canais-adk

O que o `canais-adk` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

## Consome

Conferido em `master` @ `75b6601` (2026-12-14). Visão do serviço em [[visao-geral-canais-adk]].

### Repositórios internos

- `bots-api`: `GET /shared/v1/empresa/:cnpj` (empresa e `plano` no prefetch do Concierge, do copilot e do copilot actions), `GET /shared/v2/flags-empresas/:cnpj` (flag `allow_concierge_experts_cd`, só com `CD_SKILL_ENABLED`) e `GET /shared/v1/business-hours/:flow/status` (janela `EXPERTS`, `transferNotice`), header `x-ctbz-api-gateway-token` com `BOTS_API_KEY` (via `api(-dev).contabilizei.com.br/bots-api`) — por `src/infra/clients/bots-api/bots-api.client.ts` (prefetch em `src/application/hooks/concierge/before-agent.ts`)
- `experts-nfs`: MCPs `/v3/mcp/nota-fiscal/plataforma`, `/v3/mcp/tomador`, `/v3/mcp/emissor/atividades`, `/v3/mcp/emissor` (`emitir`, `cancelamento-listar`, `cancelamento-solicitar`, `consulta-cnpj-receita-federal`, `consulta-cep`, `consulta-cotacao-moeda`), `/v3/mcp/emissor/atendimento` e `/v3/mcp/emissor/massivo`, com ID token do Google — por `src/domain/mcp/experts-nfs/` ([[agentes-canais-adk]])
- `experts-nfs`: HTTP `GET /v3/empresa/:cnpj/elegibilidade` e `DELETE` (invalida o cache de 1h), `GET /v3/tomador/:cnpj/recently-used`, `GET /v3/notas-fiscais/plataforma/:cnpj[/last[/:documento]]`, `GET /v3/notas-fiscais/atendimento/origem/:origemId`, `GET /v3/notas-fiscais/atendimento/:cnpj/:id/documento`, `GET /v3/emissor/atividades/jornada-tributaria/:cnpj`, `GET /v3/emissor/lookup/moedas`, `GET /v3/emissor/lookup/currency-quotation/:moeda/:data` (e `POST /v1/emissor-whatsapp/emitir`, sem chamador) — por `src/infra/clients/experts-nfs/experts-nfs.client.ts`
- `zendesk-agents`: MCP `POST /mcp/platform-actions` (tools `impostos_listar_guias`, `impostos_datas_para_recalculo`, `impostos_situacao_recalculo_guia`, `impostos_simular_recalculo_guia`, `impostos_solicitar_recalculo_guia`), pelo Kong com `x-ctbz-api-gateway-token` (consumer `canais-adk-to-zendesk-agents`), `session_id` e `cnpj` sempre sobrescritos pela sessão — por `src/domain/mcp/zendesk-agents/` e `src/infra/adk-services/session-scoped-mcp.toolset.ts`
- `aida-back`: `GET /auth/functions/list` e `PUT /auth/functions/process/:functionName` (funções de negócio, 66 resolutivas bloqueadas), pelo Kong (`api-gateway.ctbz.*/aida-back`, consumer `canais-adk-to-aida-back`), token em `Authorization` sem `Bearer` — por `src/infra/clients/aida-back/aida-back.client.ts`
- `canais-certificado-digital`: `GET /v1/cd/:cnpj/contexto`, `GET /v1/cd/:cnpj/biometria`, `GET /v1/cd/:cnpj/webview-link/:tokenId`, `POST /v1/cd/:cnpj/webview-link`, `POST /v1/cd/:cnpj/fila-expressa` (respostas envelopadas em `data`), ID token em `X-Serverless-Authorization` e HMAC `CONTABILIZEI <appId>:<assinatura>` em `Authorization` — por `src/infra/clients/certificado-digital/certificado-digital.client.ts`
- `experts-service`: `GET /v1/survey-csat/history` (customer summary) e `POST /v1/feedback-hub` (reclamação, elogio, sugestão), `x-ctbz-api-gateway-token` (consumer `canais-adk-to-experts-service`) — por `src/infra/clients/experts-service/experts-service.client.ts`
- `experts-ms-nps`: `GET /v1/nps?cnpj=` (último NPS; 404 = sem NPS), `x-ctbz-api-gateway-token` (consumer `canais-adk-to-experts-ms-nps`); o survey-service prevê assumir a URL com o mesmo contrato — por `src/infra/clients/ms-nps/ms-nps.client.ts`
- `atendimento-zendesk`: `GET /api/v1/bots/whatsapp/experts/atendimento/tempo-medio` (tempo médio de resolução), `x-ctbz-api-gateway-token` — por `src/infra/clients/atendimento-zendesk/atendimento-zendesk.client.ts`
- `atendimento-zendesk` (Pub/Sub): publica comandos de ticket (transferir, fechar, tags) em `atendimento-zendesk-atualizar-ticket` — por `src/application/tools/zendesk/transfer-to-human.tool.ts`, `close-ticket.tool.ts`, `src/application/tools/nota-fiscal/*`, `certificado-digital/tags.ts`, `hooks/concierge/retorno-ativo-guias-eventos.ts`
- `agent-eval`: `POST /score` (nota 0-100 da resposta do copilot), Cloud Run IAM (`run.invoker`) — por `src/infra/clients/agent-eval/agent-eval.client.ts`

### Libs internas

- `@contabilizei-private/zezu-core` (framework HTTP/DI), `@contabilizei-private/pino-logger` (logs), `@contabilizei-private/telemetry` (OTel, `telemetry.cjs`) — `package.json`, publicadas pelo `js-libraries` no Artifact Registry `contabilizei-tools-production`

### Infra GCP

- Cloud Run `canais-adk-dev` (`atendimento-canais-dev`) e `canais-adk-prd` (`atendimento-canais-prd`), deploy pelo repositório `pipeline` (`custom/ctbz/experts/atendimento-canais/canais-adk*.yml`)
- Pub/Sub: publica em `contabilizei-agents.bcast.metrics` (projeto `aida-stg`/`aida-prd`; subscription `contabilizei-agents.bcast.metrics.BQ` para o BigQuery e as do zendesk-agents) — por `src/infra/metrics/metric.ts`; publica em `atendimento-zendesk-atualizar-ticket` (projeto `contabilizei-crm-dev`/`contabilizei-crm`) — por `src/infra/pubsub/pubsub.client.ts`. Não assina nenhum tópico
- GCS: `KNOWLEDGE_BOOK_BUCKET` (`ctbz-aida-knowledge-book-stg`/`-prd`) e `KNOWLEDGE_BOOK_PROCESSOS_BUCKET` (`ctbz-aida-knowledge-book-processos-*`), leitura — por `src/infra/clients/knowledge-book/knowledge-book.client.ts`; `ARTIFACTS_GCS_BUCKET` (`contabilizei-agents-artifacts-dev`/`-prd`), anexos dos turnos — por `GcsArtifactService` do ADK

### Bancos e dados

- Postgres (Cloud SQL `atendimento-canais` do próprio projeto, `DATABASE_URL`): tabelas de sessão e eventos do ADK, `ticket_session` e o store de experimentos de modelo — por `src/infra/adk-services/` e `src/infra/model-experiments/`
- Firestore `aida-memoria` (projeto `aida-stg`/`aida-prd`), coleção `memoria_entidade`, leitura por CNPJ — por `src/infra/clients/memoria-cliente/memoria-cliente.client.ts` (mesmo database que o canais-certificado-digital usa, em coleções separadas)
- Firestore `aida-jarvis`, coleções `zendesk_controle_ticket` e `zendesk_message` (dados do aida-back), leitura para a saudação do copilot — por `src/infra/clients/aida/aida.client.ts`
- BigQuery `contabilizei-data.contabilizei_agents_raw.ctbz_agents_metrics`: destino das métricas (via subscription); DDL em `migrations/bigquery/`

### Terceiros

- Google Gemini pela Vertex AI (`@google/genai`, `@google/adk`): `gemini-3.7-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-3-flash-preview` no projeto `aida-stg`/`aida-prd`, location `global` — por `src/infra/llm/gemini-models.ts`
- Certisign (indireto): link da fila expressa aberto como webview, hosts em `CD_FILA_WEBVIEW_HOSTS`

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

- `zendesk-agents`: `POST`/`DELETE /apps/:agent/users/:cnpj/sessions/<conversationId>-<ticketId>` (state inicial com `user_*`, `data_atual`, `system_transfer_group_id`, `concierge_template_ativo`, `sessao_aguarda_devolutiva`), `POST /v2/agents/:agent` multipart (`user_id`, `session_id`, `text`, `files`), `PUT .../nf-devolutiva/arquivo`, `DELETE .../nf-devolutiva/pendente`, e o formato dos envelopes de resposta e dos prefixos de `SYSTEM_MESSAGE`, para os agentes `concierge_experts`, `notas_fiscais_v3_nacional`, `notas_fiscais_v3_exterior`, `notas_fiscais_massivo_v1`, `copilot_actions_agent`, `customer_summary` e `copilot_consultor`, com ID token, timeout de 4 min — por `src/modules/contabilizei-agents/canais-adk.service.ts` e `base-agents.service.ts`; proxy transparente `/proxy/canais-adk/*` (sessões de teste `T…` e rotas `/admin/*`) — por `src/modules/proxy/canais-adk/`
- `aida-back`: agente `copilot` — `GET`/`POST /apps/copilot/users/:cnpj/sessions/:sessionId`, `POST /v2/agents/copilot` multipart, `POST /apps/copilot/users/:cnpj/sessions/:sessionId/automatic-sending-eval` (lê `disparo_automatico === true`), ID token, timeout `(5, 210)` — por `contabilizeiai/clients/canais_adk_client.py` e `contabilizeiai/services/concierge/canais_agent_service.py` (escolha em `strategies/strategy_picker.py`, ver [[planos-e-roteamento-canais-adk]])
- `atendimento-canais-admin`: sessões e `/admin/models`, `/admin/experiments`, `/admin/sessions` pelo proxy do zendesk-agents (`/api/proxy/zendesk-agents/proxy/canais-adk/...`) — por `src/routes/api/proxy/zendesk-agents.$.tsx`; lê os logs do Cloud Run `canais-adk-prd` (`CD_LOG_SERVICE`) no painel de CD e os eventos de métrica — por `src/env.ts`
- `atendimento-zendesk` (indireto): aba Consultor do zendeskapp do concierge → zendesk-agents → `copilot_consultor` — por `src/domain/zendeskapps/concierge/consultor/zendeskapp-concierge-consultor.controller.ts`
- `zendesk-agents` e BigQuery (Pub/Sub): consomem os eventos de `contabilizei-agents.bcast.metrics` (`zendesk-agents.sub.etl.agent-latency`, `zendesk-agents.sub.v1.agents-control.on-metrics`, `contabilizei-agents.bcast.metrics.BQ`) — payload `MetricPayload` de `src/infra/metrics/metric.ts`
- `atendimento-zendesk` (Pub/Sub): executa os comandos de ticket que este publica em `atendimento-zendesk-atualizar-ticket`

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-11-19 sobre `master` @ `7075873` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

- `experts-nfs` (201×): `.env.example:21`, `src/application/agents/concierge-experts/certificado-digital/nf-contexto.ts:2`, `src/application/agents/concierge-experts/certificado-digital/status-pedido.ts:5`
- `zendesk-agents` (113×): `.env.example:94`, `src/application/agents/concierge-experts/certificado-digital/fila-expressa.ts:155`, `src/application/agents/concierge-experts/certificado-digital/lembrete-webview.ts:11`
- `aida-back` (102×): `.env.example:49`, `src/application/agents/attempt-timeout-llm.ts:106`, `src/application/agents/copilot/model.ts:10`
- `bots-api` (81×): `.env.example:35`, `src/application/agents/concierge-experts/certificado-digital/horario-fila-expressa.ts:2`, `src/application/agents/concierge-experts/index.ts:51`
- `agent-eval` (54×): `.env.example:55`, `src/application/use-cases/automatic-sending-eval/automatic-sending-eval.use-case.ts:6`, `src/application/use-cases/automatic-sending-eval/judges/quality.judge.ts:1`
- `experts-service` (28×): `.env.example:45`, `src/application/hooks/customer-summary/before-agent.ts:7`, `src/application/tools/experts-feedback/register-feedback.tool.ts:7`
- `canais-certificado-digital` (24×): `.env.example:23`, `src/application/agents/concierge-experts/certificado-digital/contexto-cd.ts:8`, `src/application/agents/concierge-experts/certificado-digital/contrato-cd.ts:2`
- `atendimento-zendesk` (22×): `src/application/hooks/notafiscal/oferta-renovacao-after-model.ts:40`, `src/application/tools/zendesk/get-average-resolution-time.tool.ts:3`, `src/infra/pubsub/pubsub.client.ts:34`
- `contabilizei-agents` (11×): `src/infra/metrics/otel.ts:3`, `src/infra/pubsub/pubsub.client.ts:28`, `src/application/agents/artifact-service.spec.ts:39`
- `emissor-whatsapp` (4×): `src/domain/empresa/empresa.types.ts:24`, `src/infra/clients/experts-nfs/experts-nfs.client.ts:39`, `src/infra/clients/experts-nfs/experts-nfs.client.spec.ts:207`
- `contabilizei-guias` (3×): `docs/concierge-experts.md:55`
- `experts-ms-nps` (2×): `.env.example:41`
- `atendimento-canais-admin` (2×): `src/domain/feature-flags/test-session.ts:4`, `src/presentation/dev-ui/index.html:279`
- `experts-alertas` (1×): `docs/concierge-experts.md:483`
- `aida-knowledge` (1×): `src/domain/knowledge-book/index.ts:23`
- Configuração, CI e documentação citadas: `k8s-configmap`

### Repositórios que citam este

- `canais-certificado-digital` (69×): `.env.cenario.example:15`, `.env.example:30`, `api/01 - Contexto do CD.bru:26`
- `zendesk-agents` (59×): `.env.example:29`, `src/modules/agents/whatsapp/agent/agent-envelope.ts:51`, `src/modules/contabilizei-agents/index.ts:3`
- `atendimento-canais-admin` (42×): `src/routes/bots/agents/-AnalyticsFerramentasSection.tsx:500`, `src/routes/bots/agents/-AnalyticsTrilhaSection.tsx:55`, `src/routes/bots/agents/-adkSession.ts:84`
- `agent-eval` (8×): `deploy.sh:48`, `scripts/simulate-canais.ts:2`, `README.md:158`
- `survey-service` (8×): `src/modules/nps/nps.router.ts:78`, `src/modules/nps/nps.router.spec.ts:46`, `docs/PLAN.md:182`
- `monitoria-ia` (3×): `src/internal/infra/knowledge-book/tools.ts:16`, `src/internal/infra/knowledge-book/types.ts:45`
- `atendimento-zendesk` (2×): `src/domain/zendeskapps/concierge/consultor/zendeskapp-concierge-consultor.controller.ts:17`
- Configuração, CI e documentação que citam este (gateway, configmaps, roles, diagramas, coleções): `atalhos`, `ide-bahcode`, `k8s-configmap`, `kong-config`, `pipeline`

### No grafo manual ([[grafo-chamadas-canais]])

- Consome: `aida-back`, `experts-nfs`, `experts-service`, `bots-api`, `atendimento-zendesk`
- Consumido por: `atendimento-canais-admin`, `zendesk-agents`, `aida-back`

### Libs internas

- `@contabilizei-private/pino-logger` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/telemetry` (`package.json`) — publicada por `js-libraries`
- `@contabilizei-private/zezu-core` (`package.json`) — publicada por `js-libraries`

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

- **Tópico**: `atendimento-zendesk-atualizar-ticket`, `contabilizei-agents.bcast.metrics`
- **Fila Cloud Tasks**: `emissor-whatsapp`
- **Cloud Run / function**: `bots-api`, `canais-adk-dev`, `contabilizei-agents`, `emissor-whatsapp`, `experts-nfs`

### Bancos e dados

- Cloud Storage: `@google-cloud/storage`
- Firestore: `@google-cloud/firestore`
- Pub/Sub: `@google-cloud/pubsub`

### Terceiros

- Google Gemini / Vertex AI: `@google/genai`

<!-- deps:auto:fim -->
