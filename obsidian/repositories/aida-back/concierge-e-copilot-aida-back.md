---
name: concierge-e-copilot-aida-back
description: "Concierge e copilot no aida-back (master 04406c225, 2026-12-14): como a mensagem do WhatsApp/chat chega, ai_flag (autopilot x copilot), strategy_picker (Default/Jarvis, ADK/contador-inteligente, Copilot Experts legado, Copilot Experts canais-adk), regra plano → fluxo, saudação Experts, envio automático, transferência, o que foi para o canais-adk, rotas, filas, flags e armadilhas"
metadata:
  type: reference
tags:
  - aida-back
  - concierge
  - copilot
  - experts
  - canais-adk
repositorio: aida-back
retrato: "master 04406c225 (GitLab ctbz/inteligencia-artificial/atendimento/aida-back), 2026-12-14"
atualizado_em: 2026-12-14
---

# Concierge e copilot no aida-back

Retrato da master `04406c225` de 2026-12-14. Visão do ecossistema (Concierge Experts no `canais-adk`, `zendesk-agents`, `zendeskapp-concierge`) em [[ecossistema-concierge]]; planos em [[planos-e-funcionalidades]]. Como rodar e testar: [[rodar-e-testar-aida-back]].

## Resumo

- "Concierge" no aida-back é o **motor de resposta do atendimento ON** (WhatsApp, chat, Mensagens, Sunshine API): recebe cada mensagem do Zendesk, decide se a IA responde, escolhe uma **estratégia** (`strategy_picker`) e grava a resposta. O nome vem da época em que tudo isso era o "Concierge"; hoje convive com o **Concierge Experts** do `canais-adk`, que é outra coisa (agente de triagem do WhatsApp Experts) e que o aida-back não conhece pelo nome.
- Quem decide o **modo** é a `ai_flag` do **responsável (assignee) do ticket**, coleção Firestore `ai_flag` do projeto `aida-*`: `type` `autopilot` (a IA fala com o cliente, ex: o usuário "Contador Inteligente") ou `copilot` (assessor humano recebe sugestão). Sem `ai_flag` ativa no assignee, o aida-back não processa a mensagem (`is_valid_message_to_process`, "atendente não é concierge").
- **Copilot** = sugestão de resposta para o assessor humano, gravada no Firestore do CRM (doc `AIDA/<ticket_id>` e a projeção `concierge_sugestoes/<ticket_id>`), que o `zendeskapp-concierge` escuta. No Experts, a sugestão pode ser **enviada sozinha** ao cliente (envio automático) se a `ai_flag` do assessor tiver `resposta_automatica`.
- Não há chamada da Ultimate ao aida-back no código: o "concierge vindo da Ultimate" é o ticket que o **bot da Ultimate derruba (drop) num grupo de IA do Zendesk** (ex: `AIDA Geral [WhatsApp] [BP]`, `AIDA [Ativação] ...`), atribuído ao "Contador Inteligente" (autopilot). Segue ativo: é o caminho principal do BP. Ver "Concierge vindo da Ultimate".

## Como a mensagem chega

1. Zendesk → tópicos do projeto CRM (`zendesk-webhooks-messages`, `-tickets`, `-comments`) → assinaturas push para o `aida-back-prd`: `/auth/zendesk_worker/nova-mensagem`, `/atualizacao-ticket`, `/novo-comentario` (catálogo [[pubsub-aida-prd]]). Não passa pelo `zendesk-agents`.
2. `handle_new_message` (`contabilizeiai/services/zendesk/zendesk_service.py`) grava a mensagem (Firestore `zendesk_message`), confere se o ticket está `Aberto` no controle (`zendesk_controle_ticket`) e enfileira `POST /auth/concierge/new-message {"message_id"}` na fila Cloud Tasks `aida-autopilot-new-message`, com 10 s de atraso (`agendar_processamento_concierge`).
3. A atualização de ticket (`handle_update_ticket`) mantém o doc `zendesk_controle_ticket` (aqui é gravado o `canais_adk_mode`, `rag_source`, `jarvis_model` etc., `ZendeskTicketService.update_zendesk_controle_ticket`) e, na troca de responsável, enfileira `/auth/concierge/update-check-ticket` (fila `aida-update-ticket`), que reprocessa a última mensagem quando o ticket cai num usuário com `ai_flag`.
4. `POST /auth/concierge/new-message` → `processar_concierge_zendesk_with_lock` (locks no Redis por mensagem e por conversa) → `processar_concierge_zendesk` → filtros (`is_ticket_elegivel_para_processamento`: via WhatsApp/Chat/Mensagens/Sunshine e ticket não resolvido; `pre_check_ticket`; transferência ativa; desvio OFF→ON) → `process_zendesk` (`contabilizeiai/services/concierge/concierge_service.py`).
5. `process_zendesk`: modo pela `ai_flag` (`_resolver_ai_mode`), identificação de ativação, Premium, contador parceiro, transcrição de anexos/áudio, pré-checks, `process_message` → `run_concierge` → `pick_concierge_strategy` → `strategy.executar()`.
6. Resposta: grava no Firestore do CRM (`create_or_update_ticket_firestore_crm` → `AIDA` + espelho `concierge_sugestoes`); em **autopilot não supervisionado** agenda `POST /auth/concierge/send-message` na fila `aida-autopilot` (5 s, `ConciergeEnfileiradorService.agendar_envio_mensagem`), que publica no tópico `atendimento-zendesk-enviar-mensagem-sunshine` do CRM (quem grava no Zendesk é o `atendimento-zendesk`). Em copilot nada é enviado, salvo o envio automático do Experts.

## Estratégias (`contabilizeiai/services/concierge/strategies/strategy_picker.py`)

Todas herdam de `ConciergeStrategy` (`concierge_strategy.py`), um template: classificar tema/fila → reatendimento → blocklist → super-ouvidoria → cliente crítico → stand-by → transbordo por status → temperatura → extrair dúvida → (sugestão desligada?) → smalltalk → `processar_jarvis_concierge` (gera) → reescrita → `finalizar_concierge`.

Ordem da escolha em `pick_concierge_strategy(dto, ticket)`:

1. **Experts em copilot** (`is_experts_strategy`: plano Experts **e** `ai_mode == COPILOT`, `contabilizeiai/utils/zendesk_utils.py`):
    - `canais_adk_mode` verdadeiro no doc de controle do ticket (`is_canais_adk_mode`, `services/concierge/canais_adk_mode.py`) → **`ConciergeCopilotExpertsCanaisAdk`** (`copilot_experts_canais_adk.py`): manda a fala crua do cliente ao agente `copilot` do **canais-adk** (`CanaisAgentService`, `CanaisAdkClient`), sem extração de dúvida, sem smalltalk e sem reescrita; só põe a saudação por template. Se o canais-adk falha, responde "Agente indisponível." (não cai mais no Jarvis).
    - senão → **`ConciergeCopilotExperts`** (`copilot_experts.py`), o legado: extração de dúvida, Jarvis do próprio aida-back (`concierge_jarvis_service`, `is_experts=True`), reescrita e saudação Experts por LLM. Pula 24/7, transferência por tag, blocklist, super-ouvidoria, cliente crítico e temperatura.
2. **ADK** (`is_adk_strategy`, `strategies/adk/strategy_picker_adk.py`) → **`ConciergeAdkStrategy`** (`concierge_adk_strategy.py`): `POST {CONTADOR_INTELIGENTE_HOST}/contador-inteligente/api/v1/run` no serviço `contador-inteligente` (Python/Google ADK, `aida-prd`, repo `ctbz/inteligencia-artificial/atendimento/contador-inteligente`). Vale, nesta ordem:
    - `adk_mode` já gravado no controle do ticket (pegajoso: decidido na 1ª mensagem, não muda depois);
    - atendimento de **ativação** (origem `abertura`/`migracao`, fila de entrada da ativação ou `fase_ativacao` no controle) com a flag `ativacao_adk_mode`;
    - **Bank**: flag `fila_bank` e fila/tema `Bank`;
    - **emissão/cancelamento de NF**: flag `emissao_notas_adk_mode`, tema ENFS (ou FAT + subtema "Notas Fiscais") e palavra-chave de emitir/cancelar na conversa (log `[ADK-EMISSOR-NF-ROUTING]`);
    - por fim a flag `adk_mode` por CNPJ. O resultado é gravado em `adk_mode` no controle (e `mudou_jarvis_para_adk` quando virou).
3. **`ConciergeDefaultStrategy`** (`concierge_default_strategy.py`): Jarvis do aida-back (RAG em Pinecone ou knowledge book, `rag_source` do controle), reescrita e saudação.

O `strategy_picker` do DTO (`StrategyPicker.DEFAULT/EXPERTS`) **não** escolhe nada: é só preenchido pela estratégia escolhida.

## Regra de plano → fluxo

O plano vem de `organization_plano` do ticket (contém "EXPERT") ou, sem ele, das tags `expert_essencial_plano`, `expert_pro_plano`, `plano:experts`, `expert_pro` (`is_ticket_plano_experts`, `utils/zendesk_utils.py`). No autopilot, o pre-check usa o plano da empresa (`plano`/`planoPagamentoDescricao` com "EXPERT", `is_client_experts_autopilot` em `functions/empresa/empresa_functions.py`). Planos conhecidos: `enums/plano.py` (Básico, Padrão, Avançado, Experts Essencial, Experts, Experts Pro, Multibenefícios, Premium).

| Plano | Responsável do ticket (`ai_flag`) | Fluxo no aida-back | Onde no código |
| --- | --- | --- | --- |
| **Experts** | assessor humano com `copilot` e ticket com `canais_adk_mode=true` | **copilot do canais-adk** (agente `copilot`), sugestão ao assessor; envio automático decidido pelo canais-adk | `strategy_picker.py`, `canais_adk_mode.py`, `copilot_experts_canais_adk.py` |
| **Experts** | assessor humano com `copilot`, sem `canais_adk_mode` | **copilot Experts legado** (Jarvis do aida-back), sugestão; envio automático pelos validadores do aida-back | `copilot_experts.py` |
| **Experts** | `autopilot` (Contador Inteligente) | **transfere para humano** ("Ticket experts autopilot"; fora do horário manda a mensagem de fechado e não transfere) | `pre_check_ticket` / `valida_cliente_experts_autopilot` em `concierge_service.py` |
| **Experts** em ativação | `autopilot`, fila de Ativação com `ativacao_atender_expert` ON, ou fila geral com o gate da ativação decidindo "ativação" | segue como cliente comum → **ADK** (`ativacao_adk_mode`) | `_expert_segue_para_a_ativacao` em `concierge_service.py` |
| **Básico, Padrão, Avançado, Multibenefícios** ("BP") | `autopilot` ou `copilot` | **ADK/contador-inteligente** (ativação, Bank, emissão de NF ou `adk_mode`) ou **Default/Jarvis** do aida-back. Multibenefícios não tem desvio próprio (só o tema `COR` do classificador) | `strategy_picker_adk.py` |
| **Premium** | `autopilot` | Fortaleza/Joinville com `trava_premium_whatsapp_contador` ON: mensagem com o WhatsApp do contador parceiro e encerra; senão gates do contador parceiro (`validar_contador_parceiro*`); na fila de entrada da ativação transfere em silêncio (`ativacao_premium_transfere`) | `validar_empresa_premium`, `valida_premium_nao_atendido` |
| qualquer | sem `ai_flag` ativa | **humano, sem IA** (aida-back ignora a mensagem) | `is_valid_message_to_process` |

O **Concierge Experts** (agente `concierge_experts` do `canais-adk`, triagem do WhatsApp Experts) não aparece nessa escolha: no aida-back um ticket Experts em autopilot é transferido. A triagem Experts roda fora do aida-back (`zendesk-agents` → `canais-adk`); o aida-back só entra quando o ticket chega num assessor com `ai_flag` copilot.

## Concierge vindo da Ultimate (legado, ainda ativo)

- O bot de WhatsApp da Ultimate faz o menu e o roteamento e "derruba" o ticket num grupo do Zendesk (ver `ultimate/` no vault: [[rollout-ia-ativacao]], [[testes-roteamento-bp-n1-n2]]). Os grupos `AIDA ...` (ex: `AIDA Geral [WhatsApp] [BP]` `22427993443100`, `AIDA Geral 24/7 [WhatsApp] [BP]` `23609834550556`, `AIDA [Ativação] [WhatsApp] [BP]` `29248769628572`, `AIDA [Ativação] [WhatsApp] [Experts]` com rollout de ~42%) são atendidos pelo usuário "Contador Inteligente" (`ZENDESK_ASSIGNEE_ID_CONTADOR_INTELIGENTE`, `ai_flag` autopilot).
- A partir daí é o caminho normal do aida-back (webhook → `new-message` → estratégia). Não existe rota específica da Ultimate no aida-back (nenhuma referência a "ultimate" no código; só o filtro de nomes de fila `Ultimate` na análise de transferência, commit `0e09503b5` de 2025-10).
- Então "concierge da Ultimate" = BP (e ativação) atendidos em autopilot pelo aida-back depois do drop do bot. **Segue ativo** em 2026-12: o roteamento BP N1/N2 (PRD-176795) ainda cai nesses grupos.

## Peças do fluxo

- **Saudação Experts** (`services/concierge/concierge_saudacao_experts_service.py`): legado gera por LLM (`gemini_3_1_flash_lite`, inicial ou de continuação); canais-adk usa template "Olá, tudo bem? Me chamo {primeiro_nome}." (+ "Vou seguir com o seu atendimento." na continuação). Não saúda se o assessor já se apresentou.
- **Enfileirador** (`concierge_enfileirador_service.py`): `agendar_envio_mensagem` (autopilot não supervisionado → `/concierge/send-message`, fila `aida-autopilot`; arma a cadência da ativação e anexa documentos da Prefeitura) e `scheduling_send_message_for_copilot_automatic_response` (→ `/concierge/send-automatic-copilot-response`, mesma fila).
- **Envio automático do copilot** (`services/concierge/automatic_sending/`):
    - Porta de entrada: `ai_flag.resposta_automatica` do assessor (`validator.has_automatic_sending_flag`).
    - Legado: validadores `evaluate_response_for_automatic_sending` (semantic search do request, categoria elegível, conteúdo crítico, guardrails por LLM, RAGAS).
    - canais-adk: `POST {CANAIS_ADK_URL}/apps/copilot/users/{cnpj}/sessions/copilot-{ticket_id}/automatic-sending-eval` → `disparo_automatico is True` (kill switch `disparo_automatico_canais_adk_endpoint_habilitado`, falha = sem envio); sem debounce configurado usa 20 s.
    - `scheduler.schedule_message_sending`: claim por `client_previous_message_id` (`concierge_automatic_sending_controll_one_processing`), debounce por tema (`concierge_automatic_sending_debounce`), quebra em partes, grava `automatic_sending` no doc AIDA (o app mostra a contagem) e enfileira as partes.
    - Assessor pode **cancelar** (`/concierge/cancelar-envio-automatico`) ou **pausar** por ticket (`/concierge/pausar-envio-automatico`, `concierge_automatic_sending_pause_minutes` no ConfigCat, padrão 10 min).
    - Análise do fluxo: `docs/fluxo_send_automatic_copilot_response.md` e `docs/analise_fluxo_envio_automatico_copilot.md` no repo.
- **Transferência** (`services/concierge/concierge_transference_service.py`, `services/transference/transference_service.py`): transferência por pré-check, temperatura, cliente crítico, pedido de humano (análise da última resposta, `/concierge/transference_analyse`, fila `aida-transference`), migração/Premium da ativação. A exceção `TransferenciaException` vira `TransferenciaZenDeskException` em `concierge_api.py` e `verifica_transferencia_zendesk_exception` move o ticket. `POST /concierge/transferir` (botão do app) só age em ticket de autopilot (`ZendeskService.processar_transferencia`).
- **Jarvis** (`services/concierge/concierge_jarvis_service.py`): o gerador de resposta do aida-back (RAG + prompt versionado). Usado pelo Default e pelo copilot Experts legado, e exposto para o OFF em `/concierge/call-jarvis` e `/concierge/call-jarvis/knowledge` ([[ecossistema-atendimento-off]]).
- **Sugestão desligada por guardião**: flag `copilot_gerar_sugestao` (segmento por e-mail). Vale só para Default/ADK em copilot; o Experts ignora (`permite_desligar_sugestao_copilot = False`) porque a sugestão alimenta o envio automático.

## O que foi para o canais-adk

- Ago/2026 (`ffcb8517b`): estratégia própria `ConciergeCopilotExpertsCanaisAdk`. A geração da resposta do copilot Experts passou para o agente `copilot` do `canais-adk`, por ticket, controlada pela flag ConfigCat **`canais_adk_mode`** (avaliada com `cnpj` e atributos `is_experts` e `assignee_email`, gravada no controle do ticket em cada atualização, `__update_canais_adk_mode` em `services/zendesk/zendesk_ticket_service.py`).
- A decisão do envio automático nesse braço também é do canais-adk (`automatic-sending-eval`). O aida-back continua dono do recebimento, filtros, classificação de tema (pode ser assíncrona com `classificador_temas_assincrono_copilot`), transferência, gravação no Firestore do CRM e agendamento do envio.
- O legado (Jarvis) segue no código para quem não migrou; a flag por ticket é o rollout. O `canais-adk` chama de volta o aida-back pelas funções (`/auth/functions/process/...`, `/auth/functions/list`).

## Rotas (blueprint `concierge`, prefixo `/auth/concierge/`, `contabilizeiai/apis/concierge_api.py`)

São ~80 rotas; as do concierge/copilot:

| Rota | Quem chama | O que faz |
| --- | --- | --- |
| `POST new-message` `{message_id}` | Cloud Tasks (`aida-autopilot-new-message`) | processa a mensagem (fluxo acima) |
| `POST update-check-ticket` `{ticket_id}` | Cloud Tasks (`aida-update-ticket`) | reprocessa ao atribuir a usuário com `ai_flag` |
| `POST reprocessar` `{ticket_id}` | `zendeskapp-concierge` (via Kong `/atendimento/zendesk/apps/aida`) | reprocessa a última mensagem |
| `POST send-message` (AidaDTO) | Cloud Tasks (`aida-autopilot`) | envia a resposta do autopilot |
| `POST send-automatic-copilot-response` | Cloud Tasks (`aida-autopilot`) | envia uma parte do envio automático do copilot |
| `POST cancelar-envio-automatico`, `pausar-envio-automatico` | `zendeskapp-concierge` | cancela/pausa o envio automático |
| `POST transferir`, `copy-message`, `ticket-visualizado`, `feedback` | `zendeskapp-concierge` | ações da tela do assessor |
| `GET/POST/DELETE flag` | `zendesk-agents` (`GET`, `src/modules/aida-back/ai-flag.service.ts`), Bruno | consulta/grava `ai_flag` |
| `POST simulate/chat`, `async/simulate/chat`, `GET simulate/chat/<request_id>` | Cloud Tasks (`aida-simulador`), Bruno | simulador (sem ticket, ver armadilhas) |
| `POST call-jarvis`, `call-jarvis/knowledge` | `contador-inteligente-off` | Jarvis/base de conhecimento para o OFF |
| `POST classificar_temas_filas`, `classify-ticket`, `transference_analyse` | interno/Cloud Tasks | classificação e análise de transferência |

O `aida-front` usa o blueprint `supervisor` (`/supervisor/...`, `concierge_supervisor_api.py`, JWT do Keycloak): `POST /supervisor/flag` (tela Controle Copilot), `/supervisor/simulate-chat/start`, `/supervisor/async/simulate-chat` (Simulador). Ver [[concierge-copilot-aida-front]].

## Infra

- Cloud Run `aida-back-prd` (projeto `aida-prd`, ingress `internal`, min 4 / max 150) e `aida-back-dev` (projeto `aida-stg`, deploy pré-merge por MR; não há ambiente stg do aida-back). Config no repo `pipeline`, `custom/ctbz/inteligencia-artificial/atendimento/aida-back{,.dev,.prd}.yml` ([[cloud-run-servicos]]).
- Filas Cloud Tasks ([[cloud-tasks]]): `aida-autopilot-new-message`, `aida-autopilot`, `aida-update-ticket`, `aida-classifier`, `aida-simulador`, `aida-transference`, `aida-encerramento`.
- Tópicos: consome `zendesk-webhooks-messages|tickets|comments` (CRM, push); publica `atendimento-zendesk-enviar-mensagem-sunshine` e `atendimento-zendesk-atualizar-ticket` (CRM) e `aida-ticket-tema` (aida, consumido pelo `sentinela-atendimento`).
- Firestore `aida-*` (`FIRESTORE_DATABASE`): `ai_flag`, `zendesk_controle_ticket`, `zendesk_message`, `concierge_requests`, `concierge_classify`, `semantic_searches`, `llm_requests`, `concierge_automatic_sending*`. Firestore do CRM (`PROJECT_CRM`, `(default)`): `AIDA` e `concierge_sugestoes`.
- Redis (`REDIS_HOST`): locks de mensagem e conversa, tentativas.
- Variáveis: `CANAIS_ADK_URL` (canais-adk, chamado direto no `run.app` com identity token do Google), `CONTADOR_INTELIGENTE_HOST` (Kong interno `http://api-gateway.ctbz.<amb>/contador-inteligente`) + `CONTADOR_INTELIGENTE_AUDIENCE`, `PROJECT_CRM`, `FIRESTORE_DATABASE`, `REDIS_HOST`, `ZENDESK_ASSIGNEE_ID_CONTADOR_INTELIGENTE`, `CONFIG_CAT_SDK` (segredo).
- Flags ConfigCat (enum `contabilizeiai/enums/config_cat_flags.py`): `canais_adk_mode`, `adk_mode`, `ativacao_adk_mode`, `fila_bank`, `emissao_notas_adk_mode`, `copilot_gerar_sugestao`, `classificador_temas_assincrono_copilot`, `disparo_automatico_canais_adk_endpoint_habilitado`, `concierge_automatic_sending_pause_minutes`, `ativacao_atender_expert`, `trava_premium_whatsapp_contador`, `ativacao_premium_transfere`.

## Armadilhas

- **O simulador nunca cai no copilot Experts**: `/simulate/chat` e `/supervisor/simulate-chat` chamam `run_concierge(dto)` sem `ticket_info`, e `is_experts_strategy` exige plano do ticket. Simulação sempre vai para ADK ou Default, mesmo com `strategy_picker: "experts"` no corpo.
- `adk_mode` é pegajoso por ticket: mudar a flag `adk_mode` não afeta ticket em andamento (precedência do valor gravado no controle).
- `canais_adk_mode` é regravado a cada atualização do ticket (`update_zendesk_controle_ticket`); falha de leitura no picker mantém o legado.
- No braço canais-adk, falha do agente vira "Agente indisponível." como sugestão (sem fallback para o Jarvis) e bloqueia o envio automático.
- Experts em autopilot fora do horário recebe a mensagem de fechado e **não** é transferido (só a ativação tem a exceção `ativacao_expert_transferir_fora_horario`).
- `POST /concierge/transferir` e o `processar_transferencia` só agem em ticket de autopilot; em copilot devolvem 200 sem fazer nada.
- Em prd o `run.app` do aida-back responde 404 de fora da VPC (ingress `internal`, CYBER-5470): a coleção `experts-bruno/aida-back` com URL `run.app` de prd não funciona da máquina local.
- Clientes do aida-back que vêm de fora (ex: `experts-nfs`) devem usar o Kong interno do próprio ambiente, nunca `run.app` (knowledge book `experts-nfs/infra-gcp-terraform.md`).

Relacionadas: [[_aida-back-indice|aida-back]], [[dependencias-aida-back]], [[ecossistema-concierge]], [[planos-e-funcionalidades]], [[ecossistema-atendimento-off]], [[grafo-chamadas-canais]].
