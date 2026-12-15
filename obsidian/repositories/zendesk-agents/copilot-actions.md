---
name: copilot-actions
description: "Copilot actions (Central de Ações do zendeskapp-concierge) no zendesk-agents: as 5 ações (emitir_nota, cancelar_nota, pdf_nota, recalcular_guia, recorrencia_nota) e o lote, os 4 gatilhos (classificação da AIDA, dicionário, ticket OFF, manual), o fluxo ponta a ponta até o experts-nfs e de volta ao app, o documento copilot_actions, flags, histórico e como testar cada ação"
metadata:
  type: reference
tags:
  - zendesk-agents
  - copilot
  - copilot-actions
  - concierge
  - nota-fiscal
repositorio: zendesk-agents
retrato: "master 6322301 (2026-12-14)"
---

# Copilot actions

Retrato de 2026-12-14, `master` @ `6322301`. Caminhos relativos a `~/repositories/ctbz_experts_atendimento-canais_zendesk-agents/src`. Visão do serviço em [[visao-geral-zendesk-agents]]; ecossistema em [[ecossistema-concierge]].

## Em uma frase

O copilot de ações acompanha o atendimento **humano** de um ticket (WhatsApp ou OFF: e-mail, follow-up de ticket fechado, formulário web), manda a conversa ao agente `copilot_actions_agent` do **canais-adk**, grava as ações que ele sugere no Firestore `copilot_actions` (CRM) e, quando o assessor aprova no app `zendeskapp-concierge` (Central de Ações), executa a ação no sistema dono (quase sempre o `experts-nfs`) e devolve o resultado ao ticket. O agente só sugere; quem executa é o zendesk-agents.

## As ações

Constante `ACTIONS` em `modules/copilot/hooks/actions.ts`; hooks de execução em `modules/copilot/hooks/execution/`.

| Ação | Quem sugere | Executor (contrato) | Status após executar | Fechamento |
| --- | --- | --- | --- | --- |
| `emitir_nota` | agente (canais-adk) ou manual no app | `experts-nfs` `POST /v3/emissor/emitir`, `origem=COPILOT_ACTIONS`, CNPJ e telefone sobrescritos pela sessão (`emitir-nota.hook.ts`, `helpers/override-cnpj-telefone-args-by-session.ts`) | `EXECUTING` | callback em `experts-nfs.bcast.nfs.result` (`AcknowledgeNfActionHook`): `EMITIDA` → `EXECUTED`, PDF enviado ao cliente pelo WhatsApp (tópico `atendimento-zendesk-enviar-mensagem-sunshine`) e comentário interno com o nome do arquivo; `ERRO_*` → `ERROR` `NF_NAO_EMITIDA` com o motivo; outro status (ex. `INELEGIVEL`) → `EXECUTED_PARTIAL` + comentário |
| `cancelar_nota` | agente ou manual | `experts-nfs` `POST /v3/emissor/cancelamento` (`cancelar-nota.hook.ts`), motivo obrigatório (`MOTIVO_OBRIGATORIO`) | `EXECUTED` (prefeitura síncrona), `EXECUTING` + `cancelamento_status=EM_ANALISE` (assíncrona) ou `ERROR` (`CANCELAMENTO_RECUSADO`, código do experts-nfs) | desfecho em `experts-nfs.bcast.cancelamento.result` (`consumers/copilot/cancelamento-desfecho.consumer.ts`): comentário interno; recusa com ticket já fechado → `POST /v3/emissor/cancelamento/{idNota}/atendimento-encerrado` (card NFEXP no experts-nfs) |
| `pdf_nota` | agente | `experts-nfs` `GET /v3/notas-fiscais/atendimento/{cnpj}/{id}/documento` → arquivo anexado ao ticket (tópico `atendimento-zendesk-enviar-arquivo-ticket`) + comentário (`pdf-nota.hook.ts`) | `EXECUTED` | imediato |
| `recalcular_guia` | **só manual** (fluxo do app) | platform action `impostos_solicitar_recalculo_guia` (mesma do Concierge, pelo `PlatformActionsService`, grava em `platform_actions`) → `contabilizei-guias` (`recalcular-guia.hook.ts`, `docs/copilot-recalculo-guia.md`) | `EXECUTING` ou `EXECUTED`, ou `ERROR` (`ARGS_INVALIDOS`, `SESSAO_INDISPONIVEL`, `RECALCULO_EM_ANDAMENTO`, código da plataforma) | poll da platform action volta para a ação e vira comentário interno |
| `recorrencia_nota` | **só manual** | `experts-nfs` `POST /v1/notas-recorrentes` (cadastro) ou `PUT /v1/notas-recorrentes/base/{idNota}` (reativação), `createdBy` = assessor (`recorrencia-nota.hook.ts`) | `EXECUTED` ou `ERROR` (`ARGS_INVALIDOS`, `SESSAO_INDISPONIVEL`, `RECORRENCIA_RECUSADA`) | imediato, comentário interno com o cadastro |
| Lote de `emitir_nota` | app (aprovação em massa, até `LOTE_MAX_ITEMS`=50) | `ActionsLoteExecutionHook` (`hooks/execution/lote/`): lote massivo único por ticket no experts-nfs (`POST /v3/lotes-massivos`, `GET /v3/lotes-massivos/{cnpj}/id/{id}`) e um `emitir` por item com `idLote`, `origem=COPILOT_ACTIONS_MASSIVO` | `EXECUTING` por item; resposta 200 com `{lote_id, results[]}` na ordem do envio, 409 se já há lote em andamento | callbacks em `zendesk-agents.sub.v1.concierge-acknowledge-nf-massivo` só atualizam a ação (`nf_status`) e agendam o digest do lote (BullMQ `COPILOT_LOTE_DIGEST`, concorrência 1), que comenta e manda os PDFs por leva |

O agente do canais-adk (`~/repositories/canais-adk/src/application/agents/copilot-actions/`) só conhece `emitir_nota`, `cancelar_nota`, `pdf_nota` e `NO_ACTION`; `recalcular_guia` e `recorrencia_nota` nascem só pelo app. Ação sem hook registrado vira `ERROR` `UNSUPPORTED_ACTION`. Exceção em qualquer hook vira `ERROR` `EXECUTION_ERROR` com o corpo do erro HTTP (`hooks/execution/index.ts`).

## Status e documento

Enums em `infra/google-cloud/firestore/crm/enums/copilot-actions.enum.ts`:

- Status: `PENDING`, `PENDING_PARTIAL` (agente marcou `partial_action`: falta dado), `EXECUTING`, `EXECUTED`, `EXECUTED_PARTIAL`, `DECLINED`, `ERROR`, `IGNORED` (resposta com `error`, `reason` ou `NO_ACTION`; guardada para métrica, não aparece como ação).
- Gatilho (`trigger`, o `TriggerCopilotActionSource` do app só conhece `MANUAL`): `AIDA_CLASSIFICATION`, `DICTIONARY_MATCH`, `MANUAL`.
- Origem: `WHATSAPP`, `EMAIL`, `TICKET_FECHADO`, `FORMULARIO_WEB` (as três últimas são "OFF": sem conversa no Sunshine).
- Estado do agente no documento: `IDLE` / `PROCESSING` (o app mostra "processando").

Documento (Firestore CRM `(default)`, coleção `copilot_actions`, um por ticket, buscado por `ticket_id`; DTO em `infra/google-cloud/firestore/crm/dtos/copilot-actions.dto.ts`): `ticket_id`, `actions[]`, `session_id`, `session_cnpj`, `session_razao_social`, `session_expires_at`, `trigger`, `origin`, `state`, `timestamp`, `tll` (expiração em 9 meses; o campo se chama `tll`, não `ttl`), `lote_id`. Cada ação: `id` (UUID), `action`, `args` (o payload do executor, em `args.data`), `identity_sha256`, `status`, `response`, `overridden_args` (o que o assessor editou), `user` (quem executou), `user_that_action_was_suggested` (responsável na hora da sugestão), `trigger`, `error`, `error_id`, `created_at`/`updated_at`/`executed_at`, `lote_id`/`lote_admin_url`/`nf_status`, `cancelamento_status`.

**Deduplicação**: nenhuma ação com a mesma identidade é sugerida de novo no ticket, em qualquer status (exceto `pdf_nota` sem nota já finalizado). Identidade por tipo em `modules/copilot/services/action-identity/` e `docs/copilot-actions-identity-dedup.md`; a checagem roda antes e de novo dentro da transação de gravação (`insertActionUnlessDuplicate`).

## Os gatilhos (quando o copilot olha o ticket)

Todos terminam em `CopilotActionsSessionService.execute` (`modules/copilot/services/actions-session.service.ts`), que cria a sessão e roda a **1ª execução**.

1. **`AIDA_CLASSIFICATION`**: a AIDA classifica a mensagem do cliente e publica em `aida-classifier-classification-event` (projeto `aida-prd`/`aida-stg`, publicado pelo `aida-classifier`). A subscription `zendesk-agents.sub.v1.copilot-actions` (criada pelo código com filtro `attributes.category="NOTA FISCAL"`, categorias em `Config.zendesk.copilot.actions.categories`; não está no terraform) entrega ao `CopilotClassificationActionsWorker` (`consumers/copilot/handle-classification-actions.consumer.ts`) → `createFromAidaClassification` (`ticket_id`, `conversation_id`, `question`). Erro dá ack (classificação é consultiva).
2. **`DICTIONARY_MATCH` no WhatsApp**: cada mensagem do Sunshine (`zendesk-webhooks-conversations` → `zendesk-agents.sub.v1.copilot-actions.dictionary-on-message`) vira job BullMQ `COPILOT_ACTIONS_DICTIONARY` (worker thread, concorrência 4). Se o texto normalizado (sem acento, minúsculo, palavra inteira) contém um termo de `COPILOT_ACTIONS_DICTIONARY` (`modules/copilot/workers/copilot-actions-on-message.worker.ts`: emitir, gerar, criar, nota, nf, nfse, faturar, cancelar, pdf, xml, invoice...), acha o ticket pela conversa (`zendesk_controle_ticket`, AIDA) e cria a sessão. Vale para mensagem do cliente **e** do atendente (`authorType` `user` ou `business`).
3. **Ticket OFF** (`zendesk-webhooks-tickets` → `zendesk-agents.sub.v1.copilot-actions.on-ticket-update`, `copilot-actions-on-ticket-update.worker.ts` + `off/off-ticket-flow.service.ts`): via e-mail, "Ticket fechado"/`closed_ticket` ou "Formulário web"/`web_form`. 1ª execução quando o dicionário casa em assunto + descrição; depois, cada comentário novo do cliente vai ao agente na mesma sessão com os anexos (cursor no Redis, um evento por ticket por vez, `OffTicketBusyError` devolve ao Pub/Sub). Ticket resolvido/fechado apaga a sessão (e vence `session_expires_at`).
4. **`MANUAL`** ("Verificar Sessão" no app): `POST /copilot/actions/session` `{ticketId, conversationId, assigneeEmail, message}`. Sem `conversationId` vira sessão OFF pela via gravada em `zendesk_ticket`. Se o ticket já teve sessão, só recria a sessão (sem 1ª execução) para as ações existentes poderem executar. Responde 422 sem CNPJ (`TicketSemCnpjError`) ou sem responsável (`TicketSemResponsavelError`), para o app manter o botão.

Guardas da criação (`eligibleAssignee`): ticket não fechado; responsável presente; **flag `actions` do responsável** (`CopilotServices.hasActionFlag`, `modules/copilot/services/actions-ai-flag.service.ts`: Firestore AIDA `aida-jarvis`, coleção `ai_flag`, campo `actions`; cache Redis `ai_flag_<email>` por 2 h; o e-mail `contabilizei4@contabilizei.com.br` é sempre negado); CNPJ nas tags/organização do ticket. Trava Redis `copilot_actions_session_lock:<ticketId>` (300 s) contra gatilhos simultâneos.

**Não há regra de plano**: o copilot de ações roda para qualquer plano (BP, Experts...) desde que o ticket esteja com um assessor que tem `ai_flag.actions=true` e a AIDA/dicionário dispare. O copilot de ações é sempre o agente do **canais-adk**; o aida-back não participa deste fluxo (ele só aparece como tools da AIDA no Mastra, `modules/mastra-tools/aida/`).

## Fluxo ponta a ponta

1. **Sessão**: `aiagent_session_service.createSessionFromTicket({agentId: 'copilot_actions_agent'})` cria a sessão no canais-adk (`POST /apps/copilot_actions_agent/users/{userId}/sessions/{sessionId}`, `sessionId` = `<conversationId>-<ticketId>`; no OFF a conversa é virtual, `email:<ticketId>` etc.). Cache Redis `copilot_actions_session:<ticketId>` por 24 h; o documento `copilot_actions` recebe `session_id`, `session_cnpj` (o `state.user_cnpj`, que é o emissor usado na execução), `session_razao_social`, `session_expires_at`. Métrica `ZENDESK_COPILOT_CLASSIFICATION_ACTIONS`.
2. **1ª execução** (`ActionsAgentCallService.callAndPersistActions`, `modules/copilot/services/actions-agent-call.service.ts`): monta o prompt com todas as mensagens do atendimento atual (Firestore `zendesk_message`, desde 3 h antes da abertura do ticket, cortando no ticket anterior da mesma conversa), a mensagem ativa que abriu o ticket e até 10 anexos (planilhas viram CSV). `state=PROCESSING`, `POST {CANAIS_ADK_URL}/v2/agents/copilot_actions_agent` (multipart `text` + `files`), `state=IDLE`.
3. **Persistência**: resposta JSON (lista de `{action, args, error?, reason?, reason_id?, partial_action?}`), normalizada; dedup por identidade; hook pós-sugestão do `emitir_nota` (`hooks/post-suggestion/emitir.usecase.ts`) preenche `args.data.metadata` (`ticket_id`, `action_id`, `origemId`), `tags=['copilot_actions']` e `origem=COPILOT_ACTIONS`; grava `PENDING`/`PENDING_PARTIAL`/`IGNORED`. Na primeira ação não ignorada do ticket, comentário interno "Nossa central de ação gerou uma nova oportunidade para você..." (tópico `atendimento-zendesk-atualizar-ticket`).
4. **Mensagens seguintes no WhatsApp**: a sessão também entra na orquestração geral (`zendesk-agents.sub.conversations`); o `AgentRunnerPicker` manda para o `CopilotActionsRunner` (`modules/copilot/agent/copilot-actions.runner.ts`). Debounce de 12 s de silêncio, no máximo 60 s; só mensagem do cliente dispara run (a do atendente vai como contexto, rotulada); o copilot nunca aborta um run em voo; a mensagem duplicada do webhook Sunshine é descartada por id. Cada run passa por `processAndPersistActions` (mesma dedup).
5. **App lê**: o `zendeskapp-concierge` escuta o documento `copilot_actions` direto no Firestore do CRM (`src/javascripts/view/app-container.jsx`) e mostra as ações e o emissor da sessão.
6. **Assessor aprova/recusa/edita**: app → BFF `atendimento-zendesk` (`POST zendeskapps/concierge/actions/execute`, `src/domain/zendeskapps/concierge/actions/zendeskapp-concierge-actions.controller.ts`) → zendesk-agents `POST /copilot/actions` (`ZendeskAgentsClient`, `src/infra/clients/zendesk-agents/zendesk-agents.client.ts`). Body `ActionsDTO` (`modules/copilot/dtos/actions.dto.ts`): `{ticket_id, action_id?, execute, user, args?, action}` ou envelope `{actions: [...]}`.
7. **Pré-execução** (`hooks/pre-execution/`), em ordem: ação manual (sem `action_id`, com `action` e `args`: gera o id e grava como `PENDING`, `trigger=MANUAL`); flag `actions` do **usuário que executa**; `action_id` obrigatório; ação existe; status em `PENDING`/`PENDING_PARTIAL`/`ERROR`; grava `executed_at`; `execute=false` → `DECLINED` e para.
8. **Execução** (`hooks/execution/index.ts`): marca `EXECUTING`, grava `overridden_args` se vieram `args`, chama o hook da ação com os args editados, grava status/resposta/erro. O emissor sai sempre da sessão do ticket, nunca dos args do front.
9. **Retorno assíncrono** pelos consumers de `experts-nfs.bcast.nfs.result` e `experts-nfs.bcast.cancelamento.result` (tabela das ações), que atualizam a ação e comentam no ticket ou falam com o cliente.

## Outras peças do copilot no repo

- **Consultor** (`modules/copilot/consultor/`): chat do assessor com `copilot_consultor` (canais-adk), em qualquer ticket. `POST /copilot/consultor/messages` grava a pergunta no `consultor_copybook` e volta na hora (o proxy de apps do Zendesk corta em 30 s); o agente responde em segundo plano e o app escuta o documento. Acesso por `consultor`/`consultor_admin`, hoje lidos da `copilot_flags` (CRM).
- **Flags admin** (`modules/copilot/flags/`, 2026-12-14): `GET/PUT /admin/copilot-flags[/:email]`, coleção `copilot_flags` (CRM), cópia da `ai_flag` da AIDA com histórico. A flag `actions` **ainda é lida da `ai_flag` (AIDA)** pelo copilot de ações; a migração é por recurso.
- **Warnings** (`modules/copilot/warnings/`): avisos para o app (`copilot_warnings`).

## Histórico

O copilot de ações nasceu com o **glener** em 2025-11-13 (`0ffc6ae feat: implement handleClassificationCopilotActions mixin for processing AIDA classification messages`, depois `03a9833 refactor: create dedicated module copilot for actions functionality`): o consumer da classificação da AIDA, a sessão do `copilot_actions_agent` e a gravação das ações no `copilot_actions`; a primeira ação foi `emitir_nota` (2025-11-24). Depois:

- 2026-03-31 (Gabriel Ganassin): gatilho por dicionário nas mensagens (BullMQ em worker thread).
- 2026-05-25 (Gabriel Ganassin): `cancelar_nota` e ações manuais (`ManualActionPreExecutionHook`); 2026-06-17: `pdf_nota`.
- 2026-09-22 (Henrique Aurelio): lote massivo com digest e PDFs.
- 2026-10-06/07 (Henrique Aurelio): consultor e deduplicação por identidade.
- 2026-11-11 e 2026-11-24 (Henrique Aurelio): `recalcular_guia` e `recorrencia_nota`; 2026-11-13: tickets OFF com anexos e e-mails seguintes.
- 2026-12-09 a 12-14: nota com erro vira `ERROR` (PRD-181932), "Verificar Sessão" com sessão vencida (PRD-182583), `copilot_flags` no CRM.

Autores em `modules/copilot` + `consumers/copilot` (488 commits): Henrique Aurelio 204, glenerpizzolato 169, Gabriel Ganassin 106, outros 9.

## Como testar cada ação

Pré-requisitos e ambiente local em [[rodar-e-testar-zendesk-agents]]. Em dev, pelo Bruno (`docs/bruno/copilot/`, ambiente `dev`, `token_kong` no `.env` da coleção) ou pelo app no Zendesk de dev. Nada contra prd.

1. **Ter um ticket de dev elegível**: WhatsApp, aberto, com responsável cujo e-mail tem `actions=true` na `ai_flag` (Firestore `aida-stg`, banco `aida-jarvis`), e com CNPJ (organização/tags). Sem isso a sessão não nasce (gatilhos automáticos só logam; o manual devolve 422).
2. **Criar a sessão e a 1ª sugestão**: mandar no WhatsApp de teste uma mensagem com termo do dicionário (ex. "preciso emitir uma nota") ou chamar `POST /copilot/actions/session` (`docs/bruno/copilot/create-actions-session.bru`: `{"assigneeEmail","ticketId","conversationId","message"}`). Conferir o documento `copilot_actions` do ticket (Firestore `contabilizei-crm-dev`, `(default)`).
3. **Executar uma sugestão**: `POST /copilot/actions` com `{"ticket_id","action_id","execute":true,"user":"<email com flag>","action":"emitir_nota","args":{...}}` (`actions-execute.bru`, que hoje **não traz `action`**: acrescentar, senão a validação do zod recusa). `execute:false` recusa (`DECLINED`).
4. **Ação manual** (sem `action_id`): `copilot-actions-execute-manual.bru` (emitir) e `cancelar_nota_action.bru` (com `action_id`; para manual, tirar o id e mandar `args.data.idNotaFiscal` + motivo). `recalcular_guia`: consultar `GET /copilot/actions/recalculo-guia/guias?ticket_id=`, `/datas`, `/simulacao` e executar com `args` `{id_guia, novo_vencimento}` (`docs/copilot-recalculo-guia.md`; e2e do guias exige `GUIAS_AUTH_TOKEN` e IP liberado, `docs/guias-ambiente-teste.md`). `recorrencia_nota` e `pdf_nota` não têm `.bru`: montar a partir do payload do app (`zendeskapp-concierge/src/javascripts/modules/common/acoes/flow/recorrencia/recorrencia.js`) ou do `args` que o agente sugeriu.
5. **Lote**: `actions-execute-lote.bru` / `actions-execute massivo.bru` (`{"actions":[...]}` só com `emitir_nota` e `execute:true`, mesmo `ticket_id` e `user`).
6. **Retorno da NF sem esperar o experts-nfs**: publicar no `experts-nfs.bcast.nfs.result` de **dev** (`contabilizei-experts-dev`) com atributo `origem=COPILOT_ACTIONS` e o `ConciergeAcknowledgeNfDTO` (`modules/copilot/dtos/acknowledge-nf.dto.ts`: `metadata.ticket_id`, `metadata.action_id`, `status`, `linkNota`, `numeroNota`...). Atenção: o worker de dev do cluster consome a mesma subscription; para testar só local, usar o emulador.
7. **Unitários do copilot** (rápido, sem dependências): `NODE_ENV=test pnpm vitest run src/modules/copilot src/consumers/copilot`.
