---
name: visao-geral-canais-adk
description: "Visão geral do canais-adk: hub de agentes Google ADK (TypeScript) do time atendimento-canais; onde roda (Cloud Run em atendimento-canais-dev/prd), rotas da API, como zendesk-agents e aida-back o chamam, sessão, envelopes, infra (Postgres, Vertex, Firestore, GCS, Pub/Sub) e interruptores por variável de ambiente"
metadata:
  type: reference
tags:
  - canais-adk
  - concierge
  - copilot
  - adk
  - gemini
repositorio: canais-adk
retrato: "master 75b6601 (2026-12-09), conferido em 2026-12-14"
---

# canais-adk: visão geral

Retrato do código em `master` @ `75b6601` (2026-12-09), conferido em 2026-12-14. Agentes um a um em [[agentes-canais-adk]], plano do cliente x agente em [[planos-e-roteamento-canais-adk]], como rodar em [[rodar-e-testar-canais-adk]], armadilhas em [[armadilhas-canais-adk]], dependências em [[dependencias-canais-adk]]. Visão do ecossistema em [[ecossistema-concierge]] e [[planos-e-funcionalidades]].

## O que é

Hub de agentes LLM feitos com o Google ADK em TypeScript (`@google/adk` 1.5.0, `@google/genai`), servidos por Fastify sobre o framework interno Zezu (`@contabilizei-private/zezu-core`). Repositório GitLab `ctbz/experts/atendimento-canais/canais-adk`, squad experts (`project-config.json`). Todos os agentes usam Gemini pela Vertex AI (`GOOGLE_GENAI_USE_VERTEXAI=TRUE`, `GOOGLE_CLOUD_LOCATION=global`, projeto `aida-stg` em dev e `aida-prd` em prd); os ids dos modelos ficam em `src/infra/llm/gemini-models.ts` (`FLASH = gemini-3.7-flash`, `FLASH_LITE = gemini-3.5-flash-lite`, `FLASH_LITE_3_1 = gemini-3.1-flash-lite`, `FLASH_PREVIEW = gemini-3-flash-preview`).

São nove agentes registrados em `src/application/agents/index.ts` (`definitions`), cada um com rota própria: `concierge_experts` (a "triagem" do WhatsApp Experts, com os subagentes de NF, NF exterior e certificado digital), `copilot` (sugestão de resposta ao atendente, chamado pelo aida-back), `copilot_actions_agent`, `copilot_consultor`, `customer_summary`, `notas_fiscais_v3_nacional`, `notas_fiscais_v3_exterior`, `notas_fiscais_massivo_v1` e `knowledge_book_agent`. O agente é reconstruído a cada requisição (`BaseAgent`), então variável de ambiente lida no build vale na próxima mensagem.

## Onde roda

- **Cloud Run** `canais-adk-dev` (projeto `atendimento-canais-dev`) e `canais-adk-prd` (projeto `atendimento-canais-prd`), `us-central1`, privado (`ALLOW_UNAUTHENTICATED: false`, só IAM). Não roda no GKE nem tem rota no Kong: quem chama usa ID token do Google. Catálogo em [[cloud-run-servicos]].
- **Deploy**: `.gitlab-ci.yml` só inclui o componente `ctbz/devops/recursos/pipeline/ci-cd`; a config fica no repositório `pipeline`, em `custom/ctbz/experts/atendimento-canais/canais-adk.yml` (jobs: build com `pnpm install --frozen-lockfile`, lint = `pnpm run typecheck && pnpm run lint:check`, test = `pnpm run test:coverage`), `canais-adk.dev.yml` e `canais-adk.prd.yml` (`SET_ENV_VARS` e `SET_SECRETS`). Não existe stg.
- **Recursos**: prd com 1 vCPU, 2Gi, concorrência 250, 0 a 10 instâncias, timeout 600s, `NODE_OPTIONS=--max-old-space-size=1536`; dev com 512Mi e no máximo 1 instância. Os dois usam a instância Cloud SQL `atendimento-canais` do próprio projeto (`ADD_CLOUDSQL_INSTANCES`) e a VPC compartilhada com egress `private-ranges-only`.
- **Imagem**: `Dockerfile` multi-stage `node:24-alpine`, pnpm 11.10.0, instala `ripgrep` (usado pela busca `kb-search-content` do knowledge book), roda `node --require ./telemetry.cjs dist/index.js` com `NODE_ENV=production`.

## Rotas da API (`src/presentation`)

| Rota | O que faz | Arquivo |
|---|---|---|
| `POST /apps/:agent/users/:userId/sessions/:sessionId` | Cria a sessão ADK com o body como `state` (mais as flags `ff_*` do `FeatureFlagService`). 400 se já existe. Se o state tem `user_ticket_id`, grava o mapeamento na tabela `ticket_session` | `api/sessions/sessions.router.ts:58` |
| `GET` / `DELETE` na mesma URL | Lê / apaga a sessão | `sessions.router.ts:106`, `:305` |
| `PUT .../sessions/:sessionId/nf-devolutiva/arquivo` e `DELETE .../nf-devolutiva/pendente` | Devolutiva da NF na sessão aberta (o zendesk-agents anexa o PDF da nota e limpa a pendência) | `sessions.router.ts:140`, `:202`; `docs/nf-devolutiva-sessao.md` |
| `POST .../sessions/:sessionId/automatic-sending-eval` | Decide o envio automático da resposta do copilot (nota do agent-eval mais juízes LLM), devolve `{ disparo_automatico }` | `sessions.router.ts:264` |
| `POST /v2/agents/<agente>` | Roda um turno. Multipart: `user_id`, `session_id`, `text` e até 10 `files` de 20 MB. Uma rota por agente (para ter métrica OTel própria) | `api/agents/agents.router.ts:70` |
| `POST /v2/agents/:agent/stream` | O mesmo turno em SSE (usado pela dev-ui) | `agents.router.ts:151` |
| `GET /admin/sessions`, `/admin/models`, `/admin/experiments` (+ `POST`, `smoke-test`, transições) | Admin de experimentos de modelo; usado pelo atendimento-canais-admin via proxy do zendesk-agents | `api/admin/*.router.ts` |
| `GET /healthz` | Health check (vem do Zezu) | confirmado rodando local |
| `GET /`, `GET /dev/agents`, `GET /dev/sessions/:agent/:userId` | Dev UI de chat, **só fora de produção** (`NODE_ENV !== 'production'`) | `presentation/dev-ui/` |

Códigos do turno: 404 agente ou sessão inexistente, 424 sem resposta final (`NoFinalResponseError`), 499 cliente desconectou (o zendesk-agents faz debounce e derruba turno superado), 504 passou do deadline do agente (o copilot tem 195s), 500 resto.

## Quem chama e como

- **zendesk-agents** (Kubernetes): `CanaisAdkService` com `CANAIS_ADK_URL` e ID token do Google (`axios_google_auth_interceptor`), timeout de 4 min. Roteia para cá os agentes da lista `CANAIS_ADK_AGENTS` (`src/modules/contabilizei-agents/agents-service.router.ts`): `concierge_experts`, `notas_fiscais_v3_nacional`, `notas_fiscais_v3_exterior`, `notas_fiscais_massivo_v1`, `copilot_actions_agent`, `customer_summary`, `copilot_consultor`. Os demais ids vão para o contabilizei-agents legado, e um agente listado em `MIGRATED_TO_MASTRA` (hoje vazio) passaria a ser servido pelo Mastra dentro do zendesk-agents. O grupo do Zendesk decide o agente (`src/modules/ai-agent/agents.mapping.ts`: grupo `CONCIERGE_EXPERTS` → `concierge_experts`, grupos `NF_IA_EXPERTS_V3_*` → NF v3, `NF_IA_MASSIVO_V1` → massivo). A sessão é `<conversationId>-<ticketId>`, `userId` = CNPJ, e o state inicial (`hydrate-session.service.ts`) traz `user_cnpj`, `data_atual`, `user_telefone`, `user_ticket_id`, `user_conversation_id`, `user_id`, `session_id`, `user_plano`, `user_razao_social`, `system_transfer_group_id` e, quando cabe, `concierge_template_ativo` e `sessao_aguarda_devolutiva`. O zendesk-agents também expõe `/proxy/canais-adk/*` (proxy transparente, usado pelo atendimento-canais-admin) e cria sessões sintéticas de teste com id começando por `T` (`src/domain/feature-flags/test-session.ts`).
- **aida-back** (Python): só o agente `copilot`, por `contabilizeiai/clients/canais_adk_client.py` (`CANAIS_ADK_URL`, ID token, timeout `(5, 210)`): cria a sessão, roda `POST /v2/agents/copilot` e chama `.../automatic-sending-eval`. Quem decide é o `strategy_picker.py` (ver [[planos-e-roteamento-canais-adk]]).
- **Indiretos**: atendimento-canais-admin (via proxy do zendesk-agents e lendo o Cloud Logging de `canais-adk-prd` no painel de CD) e o zendeskapp do concierge no atendimento-zendesk (aba Consultor → zendesk-agents → `copilot_consultor`).

## Sessão, resposta e envelopes

- **Sessão**: `DatabaseSessionService` do ADK em Postgres (`DATABASE_URL`, MikroORM, pool `ADK_DB_POOL_*`), mais as tabelas próprias `ticket_session` (`TICKET_DB_POOL_*`) e o store de experimentos de modelo. Índices de sessão declarados em `src/infra/adk-services/adk-schema-indexes.ts` antes do `init()` (o `updateSchema` do ADK apaga índice que não conhece). Anexos do turno vão para o bucket `ARTIFACTS_GCS_BUCKET` (`GcsArtifactService`) e o modelo os lê pela tool `load_artifacts`.
- **Resposta do Concierge e dos agentes de NF**: um array JSON de envelopes. `MESSAGE` (`data.type` `text` ou `file`, com botões quando cabe) vai ao cliente; `ACTION` traz `TICKET_UPDATE` (transferência, com `data.group` `ASSESSORIA_EXPERTS` ou `FATURAMENTO_EXPERTS`, `reason` em `USER_REQUESTED_TRANSFER`, `USER_UNSATISFIED`, `API_FAILURE`, `UNABLE_TO_RESOLVE`, `NOT_MAPPED`, `description` e `tags`), `TICKET_CLOSE` e `TRANSFER_PENDING`. Quem valida e executa é o zendesk-agents (`agent-envelope.ts`, schema `.strict()`); envelope inválido volta ao agente como violação. Leitura dos envelopes no código: `src/application/hooks/notafiscal/envelopes-resposta.ts` (`EnvelopesResposta`). O copilot devolve texto (a sugestão ao atendente).
- **Mensagens de sistema**: o zendesk-agents injeta `SYSTEM_MESSAGE` com prefixos combinados (`[FOLLOWUP]`, `[TRANSFERENCIA_PENDENTE]`, `[NF_ENTREGUE]`, `[NF_EM_ANALISE]`, link da guia recalculada); o prompt trata cada um.

## Infra que usa

- **Pub/Sub** (`src/infra/pubsub/pubsub.client.ts`): publica métricas em `projects/$GOOGLE_CLOUD_PROJECT/topics/contabilizei-agents.bcast.metrics` (`aida-stg`/`aida-prd`; a subscription BigQuery `contabilizei-agents.bcast.metrics.BQ` grava em `contabilizei-data.contabilizei_agents_raw.ctbz_agents_metrics`, com `dropUnknownFields`, então coluna nova exige a DDL de `migrations/bigquery/` antes do deploy) e comandos de ticket em `projects/$GCLOUD_CRM_PROJECT_ID/topics/atendimento-zendesk-atualizar-ticket` (`contabilizei-crm-dev`/`contabilizei-crm`): transferir, fechar e tags, a partir das tools `transfer_to_human`, `close_current_ticket`, `aplicar_tags_cd`, `aplicar_tags_cancelamento` e dos eventos do retorno de guias. Métrica é emitida por `Metric.fromContext(...)` (`src/infra/metrics/metric.ts`, `system_id: 'canais-adk'`).
- **Firestore** (projeto `GOOGLE_CLOUD_PROJECT`): database `aida-memoria`, coleção `memoria_entidade` (memória consolidada do cliente por CNPJ, `memoria-cliente.client.ts`); database `aida-jarvis`, coleções `zendesk_controle_ticket` e `zendesk_message` (contexto de saudação do copilot, `aida.client.ts`).
- **GCS**: knowledge book em `KNOWLEDGE_BOOK_BUCKET` (`ctbz-aida-knowledge-book-stg`/`-prd`) e o de processos em `KNOWLEDGE_BOOK_PROCESSOS_BUCKET` (lidos direto do bucket, sem RAG vetorial); anexos em `ARTIFACTS_GCS_BUCKET` (`contabilizei-agents-artifacts-dev`/`-prd`).
- **HTTP**: bots-api, experts-nfs (HTTP e MCP), zendesk-agents (MCP `platform-actions`), aida-back (funções), canais-certificado-digital, experts-service, experts-ms-nps, atendimento-zendesk e agent-eval. Contratos em [[dependencias-canais-adk]].

## Interruptores (variáveis de ambiente)

Não há ConfigCat aqui: tudo é variável de ambiente lida a cada build ou chamada (só o valor exato `'true'` liga), mais a flag de empresa no bots-api para o CD. Valores reais em `canais-adk.{dev,prd}.yml` do `pipeline`.

| Variável | Efeito | Dev | Prd |
|---|---|---|---|
| `PLATFORM_ACTIONS_DISABLED` | Kill switch: tira do Concierge o MCP `platform-actions` do zendesk-agents e a rota de recálculo de guia (`platform-actions.switch.ts`) | ausente (ligado) | ausente (ligado) |
| `CANCEL_NF_ENABLED`, `CANCEL_NF_ALLOWLIST_CNPJ`, `CANCEL_NF_ROLLOUT_PCT` | Cancelamento de NF pelos agentes de NF (`cancel-nf.switch.ts`); quem pode, por CNPJ | true, lista, 0% | true, lista, 100% |
| `CD_SKILL_ENABLED`, `CD_SKILL_FASE`, `CD_SKILL_ROLLOUT_PCT`, `CD_SKILL_ALLOWLIST_CNPJ`, `CD_GRUPO_TRANSBORDO`, `CD_FILA_WEBVIEW_HOSTS`, `CD_LINK_TELA_CD`, `CD_*` | Subagente de certificado digital, fases 1 a 7 que liberam tools (`cd-skill.*.ts`); mais a flag de empresa `allow_concierge_experts_cd` do bots-api | true, fase 2, allowlist | true, fase 2, 0% e sem allowlist (só a flag de empresa libera) |
| `NF_DEVOLUTIVA_SESSAO_ENABLED` | Devolutiva da NF dentro da sessão do Concierge (`nf-devolutiva-sessao.switch.ts`) | true | true |
| `MODEL_EXPERIMENTS_ENABLED` | Experimentos de modelo por sessão com fallback (`FallbackLlm`) | false | true |
| `AUTOMATIC_SENDING_SHADOW_MODE`, `AUTOMATIC_SENDING_MIN_SCORE`, `AUTOMATIC_SENDING_LLM_JUDGES_ENABLED`, `AUTOMATIC_SENDING_ALLOWED_TEMAS`, `AUTOMATIC_SENDING_WEIGHT_*`, `LLM_EVAL_MODEL` | Envio automático da resposta do copilot | shadow off, juízes on, temas `notas_fiscais;impostos;fator_r&prolabore` | igual |
| `ZENDESK_*_GROUP_ID` | Ids de grupo do Zendesk para as tools de transferência (NF/massivo) | ids dev | ids prd |

Flag por sessão: só `ff_knowledge_base_enabled` (`src/domain/feature-flags/feature-flags.service.ts`), allowlist fixa no código com um CNPJ, usada pelo massivo. A rota do retorno do aviso de guias não tem flag: liga pelo template do aviso (`retorno-ativo-guias.switch.ts`).

## Documentação no repositório

`AGENTS.md`/`CLAUDE.md` (regras de log e cuidados), `docs/concierge-experts.md` (630 linhas, a referência do Concierge: skills, autoridade skill x knowledge book, transferência, follow-up, transferência pendente, cancelamento, CD), `docs/retorno-ativo-guias.md`, `docs/nf-devolutiva-sessao.md`, `docs/upgrading-adk.md` (ler antes de subir o ADK: quatro arquivos dependem de internals) e `docs/zezu.md`. Knowledge book do time: `~/repositories/canais-knowledge-book-tech/knowledge-base/canais-adk/` e a ficha `fichas/ctbz_experts_atendimento-canais_canais-adk.md` (ver divergências em [[armadilhas-canais-adk]]).
