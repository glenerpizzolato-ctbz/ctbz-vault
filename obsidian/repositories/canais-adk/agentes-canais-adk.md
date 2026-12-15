---
name: agentes-canais-adk
description: "Os agentes do canais-adk um a um (concierge_experts e subagentes de NF, NF exterior e certificado digital, copilot, copilot_actions_agent, copilot_consultor, customer_summary, NF v3 nacional/exterior/massivo, knowledge_book_agent): o que fazem, quem chama, modelo Gemini, tools, hooks, prompts, estado de sessão e sistemas que consultam"
metadata:
  type: reference
tags:
  - canais-adk
  - concierge
  - copilot
  - nota-fiscal
  - certificado-digital
repositorio: canais-adk
retrato: "master 75b6601 (2026-12-09), conferido em 2026-12-14"
---

# Agentes do canais-adk

Registro em `src/application/agents/index.ts`; cada agente vira a rota `POST /v2/agents/<nome>` (ver [[visao-geral-canais-adk]]). A montagem é por `AgentBuilder` (`agent-builder.ts`), que liga modelo, `modelExperiment` (experimento de modelo por sessão quando `MODEL_EXPERIMENTS_ENABLED=true`), `leakGuard` (detector de vazamento de texto interno na resposta), instrução, tools, callbacks e `generationConfig`. Os prompts são arquivos `.md` importados como string (`tsx-md-loader.mjs`), com marcadores HTML que o código troca conforme a flag (`<!-- CANCELAMENTO_NF -->`, `<!-- RECALCULO_TEMPLATE -->`, `<!-- SAUDACAO_RECALCULO -->`, `<!-- RETORNO_ATIVO_GUIAS -->`, `<!-- PORTA_ENTRADA -->`…). Qual plano é atendido por qual agente em [[planos-e-roteamento-canais-adk]].

## concierge_experts (a "triagem" do WhatsApp Experts)

- **O quê**: conversa direto com o cliente final do Plano Experts no WhatsApp, no lugar do antigo bot da Ultimate: saúda, identifica o tema, resolve dúvida pelo knowledge book e pelas funções de leitura do aida-back, entrega documento (guia em PDF, nota, informe), emite e cancela nota pelos subagentes, recalcula guia pelas platform-actions, trata certificado digital pelo subagente e transfere ao assessor (`ASSESSORIA_EXPERTS`) o que exige ação humana. Desenho e regras em `docs/concierge-experts.md`.
- **Quem chama**: zendesk-agents, quando o ticket está no grupo Zendesk `CONCIERGE_EXPERTS` (`agents.mapping.ts`).
- **Código**: `src/application/agents/concierge-experts/index.ts`. Modelo `gemini-3.7-flash` (`GeminiModel.FLASH`), `temperature 0.2`, `thinkingLevel HIGH`, sem `topP`/`topK` (de propósito). `modelExperiment('concierge_experts')`, `leakGuard({ checkText: true })`.
- **Prompt**: `instruction.md` vai como `globalInstruction(conciergeGlobalInstruction(platformActions))`. Como o ADK aplica a `globalInstruction` do agente raiz a todos os agentes da árvore (`instructions_llm_request_processor.js` do ADK), ela vale também para os subagentes de NF, NF exterior e CD; cada subagente soma a própria `instruction`. A função resolve no build os marcadores de recálculo, CD e cancelamento e, por sessão, a devolutiva da NF e a rota do retorno do aviso de guias.
- **Tools**: `DefaultToolset` (`getRandomId`, `getSessionData`, `getCurrentDate`, `load_artifacts`), `KnowledgeBookToolset()` (`kb-search-content`, `kb-read-page`, `kb-list-directory`, bucket inteiro), `AidaToolset` (`getAidaFunctionDefinition`, `executeAidaFunction`: funções de negócio do aida-back, com 66 funções resolutivas bloqueadas em `src/infra/clients/aida-back/tools-blocklist.ts`), `ConciergeZendeskToolset` (só tempo médio de resolução, leitura), `ExpertsFeedbackToolset` (`getExpertsBusinessHours` do bots-api e `registerExpertsFeedback` no feedback-hub do experts-service), `NotaFiscalDocumentoToolset` (PDF/XML de nota), `ConciergeExpertsSkillToolset` (`list_skills`/`load_skill` com as 14 skills de tema: `impostos`, `certificado-digital`, `contabilizei-bank`, `informe-de-rendimentos`, `prolabore-e-lucros`, `declaracoes-e-documentos`, `servicos-adicionais`, `movimentacoes`, `mensalidade`, `dados-de-acesso`, `baixa-e-cancelamento`, `plano-de-saude`, `troca-de-assessor-reclamacao-elogios-sugestoes`, `falar-com-assessor`), `ZendeskAgentsMCP.platformActions()` (MCP `POST /mcp/platform-actions` do zendesk-agents, com `impostos_listar_guias`, `impostos_datas_para_recalculo`, `impostos_situacao_recalculo_guia`, `impostos_simular_recalculo_guia` e `impostos_solicitar_recalculo_guia`, este o único que grava; sai com `PLATFORM_ACTIONS_DISABLED=true`) e `verificar_renovacao_cd` (com `CD_SKILL_ENABLED`). Não há tool de transferência: transfere por envelope `ACTION TICKET_UPDATE`.
- **Hooks**: `ConciergeHooks.beforeAgent()` (`src/application/hooks/concierge/before-agent.ts`) roda o prefetch uma vez por sessão, com `Promise.allSettled` de três fontes independentes: empresa no bots-api (`GET /shared/v1/empresa/:cnpj` → `concierge_empresa`, mais a saudação de campanha por cidade em `concierge_saudacao`), flags da empresa no bots-api (`GET /shared/v2/flags-empresas/:cnpj` → `cd_flag_empresa`, só com `CD_SKILL_ENABLED`) e a memória do cliente no Firestore `aida-memoria` (`concierge_memoria_cliente`). A cada turno grava `cd_roteavel` e, uma vez, `retorno_ativo_guias`; também responde avisos do CD (status, resultado, lembrete do webview). `afterTool` e `afterModel` registram os eventos do retorno de guias e aplicam a trava da devolutiva da NF (troca `TICKET_CLOSE` por mensagem fixa enquanto a nota está pendente).
- **Estado lido**: `user_cnpj`, `user_ticket_id`, `concierge_template_ativo`, `sessao_aguarda_devolutiva`, mais o que o hook grava. O CNPJ da sessão é o `userId`.
- **Saída**: array de envelopes (`MESSAGE`, `ACTION TICKET_UPDATE`/`TICKET_CLOSE`/`TRANSFER_PENDING`). Grupos aceitos pelo zendesk-agents: `ASSESSORIA_EXPERTS` e `FATURAMENTO_EXPERTS`.
- **Rotas especiais**: retorno do aviso de guias (`docs/retorno-ativo-guias.md`, PRD-177380), follow-up por inatividade `[FOLLOWUP]` (PRD-172748), transferência pendente `[TRANSFERENCIA_PENDENTE]` (PRD-174482), devolutiva da NF `[NF_ENTREGUE]`/`[NF_EM_ANALISE]`, pedido de humano em dois turnos (skill `falar-com-assessor`, PRD-177372).

### Subagente concierge_experts_notafiscal (emissão e cancelamento de NF nacional)

- `buildNotaFiscalAgent('concierge')` em `src/application/agents/nota-fiscal/index.ts`: o mesmo agente do `notas_fiscais_v3_nacional`, montado na "porta Concierge" (bloco `porta-concierge.md` no lugar de `<!-- PORTA_ENTRADA -->`). A passagem entre raiz, NF nacional e NF exterior é `transfer_to_agent` na mesma sessão; o ticket não sai do grupo do Concierge.
- Modelo `gemini-3.7-flash`, `temperature 0`, `topK 60`, `topP 0.85`, `thinkingLevel MEDIUM`. Tools: MCPs do experts-nfs (`/v3/mcp/nota-fiscal/plataforma`, `/v3/mcp/tomador`, `/v3/mcp/emissor/atividades` com local de prestação e `resumo-impostos`, `/v3/mcp/emissor` com `emitir`, `consulta-cnpj-receita-federal`, `consulta-cep` e, com `CANCEL_NF_ENABLED`, `cancelamento-listar` e `cancelamento-solicitar`), `aplicar_tags_cancelamento`, `formatCurrencyBr`, o `knowledge_book_agent` como tool e as skills de NF (`src/application/prompts/nota-fiscal/skills`, inclusive `cancelamento-nota-fiscal`).
- Hooks: `beforeAgent` = prefetch do Concierge + `NotaFiscalHooks.beforeAgent` (`src/application/hooks/notafiscal/before-agent.ts`), que carrega uma vez por origem a janela de tomadores, a nota anterior e a elegibilidade do emissor (`GET /v3/empresa/:cnpj/elegibilidade` do experts-nfs, `hooks/notafiscal/elegibilidade.ts`, gravada em `nf_elegibilidade`, mais o aviso de CD a vencer `nf_cd_aviso`). `beforeTool` força o CNPJ da sessão e carimba `origem: WHATSAPP_IA_V3`; `afterTool`/`afterModel` cuidam da trilha de emissão, do resumo de impostos, do guard de loop de emissão e da devolutiva.
- Cancelamento (PRD-173516): só nota do mês atual e do CNPJ da sessão; as regras são do experts-nfs, o prompt só escolhe a mensagem pelo resultado (`CANCELADA`, `EM_ANALISE`, `RECUSADA`, `NAO_EXECUTADO`). Quem pode: `CANCEL_NF_ALLOWLIST_CNPJ` ou o balde do CNPJ abaixo de `CANCEL_NF_ROLLOUT_PCT` (prd 100%).

### Subagente concierge_experts_notafiscal_exterior

`buildNotaFiscalExteriorAgent('concierge')` em `src/application/agents/nota-fiscal-exterior/index.ts`: emissão para tomador estrangeiro (invoice, moeda, cotação de referência `cotacaoReferenciaTool`, `formatCurrencyExt`). Mesmo modelo e sampling do nacional, prefetch com `origin: 'ESTRANGEIRO'`, `afterToolDesfechoCotacao`.

### Subagente concierge_experts_certificado_digital (só com CD_SKILL_ENABLED)

- `src/application/agents/concierge-experts/certificado-digital/` (PRD-171735), modelo `gemini-3.7-flash`, `antiLoopBeforeTool`. Atende emissão e renovação do e-CNPJ A1: status do pedido, biometria, link de webview para senha e emissão, fila expressa da Certisign (seg-sex 9h às 17h30), presencial, agendamento de entrevista, tags `cd_*` no ticket e transbordo para `ASSESSORIA_EXPERTS` (ou `CD_GRUPO_TRANSBORDO`).
- As tools são liberadas por fase (`cd-skill.fases.ts`, `CD_SKILL_FASE` 1 a 7, cumulativas); hoje dev e prd estão na fase 2 (`consultar_status_pedido_cd`, `consultar_conhecimento_cd`, `verificar_horario_certisign`, `criar_jira_nf_bpo`, `gerar_link_webview_senha`, `consultar_biometria`, `obter_link_proximo_passo`, `entrar_fila_expressa`, mais `transferir_para_humano` e `aplicar_tags_cd`).
- O raiz só transfere para ele quando `cd_roteavel = 'true'` (ver [[planos-e-roteamento-canais-adk]]). Consulta o canais-certificado-digital (`/v1/cd/:cnpj/contexto`, `/biometria`, `/webview-link`, `/fila-expressa`) com ID token no `X-Serverless-Authorization` e HMAC no `Authorization`.

## copilot (sugestão para o atendente humano, Experts)

- **O quê**: escreve a resposta que a atendente da Assessoria Experts mandaria ao cliente no WhatsApp (o prompt fala em primeira pessoa, como "a pessoa que atende"). A resposta vira sugestão no zendeskapp do concierge e pode ser enviada sozinha se o `automatic-sending-eval` aprovar.
- **Quem chama**: só o aida-back (`CanaisAdkClient`, `COPILOT_AGENT_ID = "copilot"`), na estratégia `ConciergeCopilotExpertsCanaisAdk`. A outra metade do copilot (classificador de temas, transcrição, guardrails, gravação da sugestão, envio) fica no aida-back.
- **Código**: `src/application/agents/copilot/index.ts`. É um `SequentialAgent` com o agente de resposta e o `CopilotGreetingAgent` (confere a saudação no fim). Modelo `gemini-3.7-flash` via `AttemptTimeoutLlm` (90s por tentativa, 2 tentativas, repete resposta vazia), deadline do turno 195s (o aida-back desiste em 210s), `temperature 0`, `thinkingLevel MEDIUM`, `outputKey copilot_response`, `leakGuard({ onPersist: 'fail' })`.
- **Tools**: `DefaultToolset`, `KnowledgeBookToolset`, `AidaToolset` (com `AidaHooks.beforeToolCallback`), MCPs do experts-nfs só de leitura (plataforma, tomador, atividades e emissor com consulta de CNPJ, CEP e cotação) e `CopilotSkillToolset` (skills de tema próprias em `copilot/skills/`, com corpus e eval de roteamento).
- **Hooks**: o prefetch do Concierge (empresa, memória) e `CopilotHooks.beforeAgent()`, que lê o ticket no Firestore `aida-jarvis` (`zendesk_controle_ticket`, `zendesk_message`) e decide se a saudação é devida (`copilot_greeting_instruction`).
- **Envio automático**: `POST .../automatic-sending-eval` (`src/application/use-cases/automatic-sending-eval/`) pontua a resposta no agent-eval (`POST /score`), soma juízes LLM opcionais (qualidade, groundedness, tema) e compara com `AUTOMATIC_SENDING_MIN_SCORE` (70); com `AUTOMATIC_SENDING_SHADOW_MODE` ligado só registra. Em dev e prd o shadow está desligado e os temas liberados são `notas_fiscais;impostos;fator_r&prolabore`.

## copilot_actions_agent (ações sugeridas ao atendente)

- **O quê**: roteador (`gemini-3.1-flash-lite`, `temperature 0.1`, `thinking HIGH`) que identifica intenção de emitir, cancelar ou pedir PDF de nota e delega ao subagente `copilot_actions_nf_agent` (`gemini-3-flash-preview` com `FallbackLlm`), que devolve JSON com a ação sugerida (emissão completa ou parcial, cancelamento, `pdf_nota`), completando dados pelo histórico do emissor. Não executa: o `beforeTool` (`src/application/hooks/copilot-actions/before-agent.ts`) bloqueia `emitir`, `cancelar` e `cancelamento-solicitar` com `forbidden_action`.
- **Quem chama**: zendesk-agents (`AGENTS.CopilotActions`). O "copilot actions" do zendesk-agents é a orquestração (tela, execução da ação confirmada); o agente LLM mora aqui.
- **Hooks**: `beforeAgentHistorico` busca tomadores recentes e última nota no experts-nfs e a empresa no bots-api.

## copilot_consultor (dúvida de processo do assessor)

- **O quê**: responde ao assessor, nunca ao cliente, dúvidas de procedimento interno (regra, prazo, SLA, responsável, documentos) com base no knowledge book de **processos** (`KnowledgeBookProcessosToolset`, bucket `KNOWLEDGE_BOOK_PROCESSOS_BUCKET`). Não escreve mensagem ao cliente (isso é do copilot).
- **Quem chama**: aba Consultor do zendeskapp do concierge → atendimento-zendesk → zendesk-agents → canais-adk.
- Modelo `gemini-3.7-flash`, `temperature 0`, `thinking HIGH`; hook do Concierge para trazer empresa e memória (`{concierge_empresa?}`, `{concierge_memoria_cliente?}`).

## customer_summary (mensagens de handoff)

- **O quê**: gera o array de mensagens que acompanha a transferência ao assessor (`overview` do cliente, `conversation` correlacionando a conversa) e classifica o atendimento em `Categoria > Macro > Micro` (`ClassifierToolset`, árvore em `src/infra/clients/classifier/database.csv`).
- **Quem chama**: zendesk-agents (`src/modules/customer-summary/`, elegibilidade pela tag `allow_concierge_experts` do ticket).
- Modelo `gemini-3.5-flash-lite`, `temperature 0.1`. Hook `CustomerSummaryHooks.beforeAgent()` busca em paralelo a memória (Firestore `aida-memoria`), o último NPS (`GET /v1/nps?cnpj` do experts-ms-nps) e o histórico de CSAT (`GET /v1/survey-csat/history` do experts-service).

## notas_fiscais_v3_nacional e notas_fiscais_v3_exterior (porta direta)

Os mesmos agentes dos subagentes do Concierge, montados com `porta = 'direta'`: atendem os grupos Zendesk `NF_IA_EXPERTS_V3_NACIONAL` e `NF_IA_EXPERTS_V3_EXTERIOR` pelo zendesk-agents, com transferência entre si por tool (`transferToNfExteriorTool`/`transferToNfNacionalTool`, troca de grupo) em vez de `transfer_to_agent`, e o hook `beforeAgentDevolutiva` no lugar do prefetch do Concierge.

## notas_fiscais_massivo_v1 (emissão em lote por planilha)

`src/application/agents/nota-fiscal-massivo/index.ts`, `gemini-3.7-flash`, `temperature 0`, `thinking HIGH`. Recebe a planilha (o zendesk-agents converte XLSX em CSV e manda a URL do original no texto), valida e emite pelo MCP `/v3/mcp/emissor/massivo` do experts-nfs (`massivo-validate`, `massivo-process`), com `ZendeskToolset` completo (transferir e fechar por Pub/Sub). Usa o `knowledge_book_agent` só se a sessão tiver `ff_knowledge_base_enabled`. Grupo Zendesk `NF_IA_MASSIVO_V1`. Tem suíte e2e própria (`tests/e2e/massivo`).

## knowledge_book_agent

`src/application/agents/knowledge-book/index.ts`, `gemini-3.1-flash-lite`, `temperature 0.1`: lê o knowledge book (escopo por tema) e, opcionalmente, funções do aida-back liberadas; é usado como `AgentTool` pelos agentes de NF (`createKnowledgeBookNotaFiscal`) e também está registrado como agente avulso (útil para testar local, ver [[rodar-e-testar-canais-adk]]). A resposta sai em texto.
