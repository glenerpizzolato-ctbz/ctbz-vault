---
name: visao-geral-zendeskapp-concierge
description: "zendeskapp-concierge (app 'Assistente Inteligente' do Zendesk): onde aparece, abas (Conversa, Central de Ações, Copibook), ações manuais e do copilot (emitir/cancelar/PDF/recorrência de NF, recálculo de guia; certificado desligado), regra de plano (só a tag plano:experts), cabeçalho com elegibilidade e procuração e-CAC, chamadas ao BFF por ação, Firestore e telemetria"
metadata:
  type: reference
tags:
  - zendeskapp-concierge
  - concierge
  - copilot
  - zendesk-apps
repositorio: zendeskapp-concierge
criado_em: 2026-12-14
retrato: "zendeskapp-concierge master 0cec23e (2026-12-14), atendimento-zendesk master 8b73d268b, experts-nfs master 4663a20b"
---

# zendeskapp-concierge: visão geral

App ZAF 2.0 em React 19 (rspack, Tailwind/shadcn, React Query, Firebase) que dá ao assessor, dentro do ticket do Zendesk, a resposta sugerida pela IA, a fila de ações do copilot e o chat com o Consultor. Tudo passa pelo BFF `atendimento-zendesk` (ver [[concierge-atendimento-zendesk]]) e pelo Firestore. Contexto do ecossistema em [[ecossistema-concierge]]; como rodar em [[rodar-e-testar-zendeskapp-concierge]].

## Onde aparece

- `src/manifest.json`: nome **"Assistente Inteligente"**, `private: true`, location `support.ticket_sidebar` (`assets/iframe.html`, `flexible: true`). Só barra lateral do ticket; nada em nav bar ou top bar.
- Instalações: `app_id` **1036705** em dev (Zendesk `contabilizei1637606740`) e **1036708** em prd (`environments/zcli.apps.config.{dev,prod}.json`). Quem vê o app (restrição por grupo/papel) é configuração da instalação no Admin Center, não está no código.
- Boot em `src/javascripts/locations/ticket_sidebar.js` → `app.jsx` (`App.init`): lê `currentUser` e `ticket`, resolve o CNPJ, monta o `AuthRestClient`, faz login no Firebase com token custom do BFF e renderiza `view/app-container.jsx`.

## CNPJ do ticket

`resolveTicketCnpj` (`modules/common/acoes/flow/resolveActionCnpj.js`): tag `cnpj_zd:` → campo `cnpj` da organização → tag `cnpj:`; valor sem formato de CNPJ (ex: `cnpj:empresalogada` do bot) é ignorado. Sem CNPJ o app mostra só "Cliente sem organização vinculada" (`view/cliente-sem-organizacao.jsx`) e não chama nada da empresa. A ação usa primeiro o CNPJ dela (`user_cnpj`, `args.user_cnpj`, `args.data.emissor.cnpj`).

## Telas

`view/initial-view.jsx`, de cima para baixo:

1. **Banner de aviso** (`modules/common/CopilotWarningBanner.jsx`): o aviso aberto mais grave da coleção Firestore `copilot_warnings` (severity high/medium/low).
2. **Cabeçalho da empresa** (`view/company-eligibility.jsx`): Empresa (razão social, da elegibilidade), CNPJ, Assessor e Carteira (do `dados-experts`), **Venc. Procuração e-CAC** e o link "Dúvidas" (Google Chat em `constants/urls.js`). Botão de copiar em cada campo.
3. **Abas**:
   - **Conversa** (`modules/conversa/Conversa.jsx`): a fila de ações com controles de sessão, a "Resposta gerada" pela AIDA (`respostaGerada/RespostaGeradaIA.jsx`: copiar/enviar, transferir, reprocessar, dislike com formulário, envio automático e pausa), dados técnicos no autopilot, dúvida do cliente, histórico e a seção **Memória do cliente** (`modules/memoriaCliente`).
   - **Central de Ações** (`modules/filaAcoes/FilaAcoes.jsx` + `modules/common/acoes/Acoes.jsx`): indicadores de elegibilidade Nacional (bandeira) e Exterior (avião) com o motivo da inelegibilidade (`view/eligibility-indicators.jsx`), botão **Verificar Sessão**, **Nova Ação Manual**, a lista de ações do copilot agrupada por lote, **Cancelamento Massivo** e **Aprovação Massiva** (wizard por nota com checklist `CHECKLIST_EMISSAO`).
   - **Copibook** (`modules/consultor`): chat do assessor com o agente `copilot_consultor` (canais-adk via zendesk-agents). Só abre para quem tem liberação `consultor`; `admin` também vê as conversas dos outros assessores no ticket. A liberação é feita na tela **Controle Copilot** do supervisor (comentário em `modules/consultor/useConsultorAcesso.js`; pela base de conhecimento é a rota `/supervisor/copilot-control` do `aida-front`, não conferido no código).
4. Estados vazios: spinner enquanto a AIDA processa; "Ação nem resposta gerada disponível" (`view/concierge-sem-conteudo.jsx`) com a memória do cliente embaixo.

## Ações

Catálogo das ações manuais em `modules/common/acoes/manual/constants/ManualActionTopics.js` (chaves em `ManualActionKeys.js`):

| Tópico | Ação (chave) | Ligada | Flow |
| --- | --- | --- | --- |
| Nota Fiscal | Emitir (`emitir_nota`) | sim | `flow/form/ActionFormFlow.jsx` (tomador, invoice/moeda/cotação, impostos, local de prestação, checklist) |
| Nota Fiscal | Cancelar (`cancelar_nota`) | sim | `flow/cancel-nota/ManualCancelNotaFlow.jsx` (escolhe a nota) → `ActionFormFlow` |
| Nota Fiscal | Agendar (`agendar_nota`) | não | — |
| Nota Fiscal | PDF Nota Fiscal (`pdf_nota`) | sim | `flow/pdf-nota/PdfNotaFiscalFlow.jsx` |
| Nota Fiscal | Notas recorrentes (`recorrencia_nota`) | sim | `flow/recorrencia/RecorrenciaFlow.jsx` (corte de horário para cadastrar) |
| Impostos | Recalcular guia (`recalcular_guia`) | sim | `flow/recalculo-guia/RecalcularGuiaFlow.jsx` (só datas do mês corrente) |
| Impostos | Consultar / Regularizar / Agendar | não | — |
| Certificado | Emitir / Renovar / Instalar | **tópico desligado** | — |

- **Certificado digital não tem ação no app**: o tópico está `enabled: false`. O CD do concierge acontece no WhatsApp, pelo canais-adk chamando o [[visao-geral-canais-certificado-digital|canais-certificado-digital]].
- **Ações do copilot** (sugeridas pelo agente) chegam pela coleção Firestore `copilot_actions` (filtro `ticket_id`), com `status` (PENDING, EXECUTING, EXECUTED, EXECUTED_PARTIAL, DECLINED, ERROR; `IGNORED` é escondida) e são revisadas no mesmo `ActionFormFlow` (`type: 'action-review'`, manda `action_id`). A descrição de cada card sai de `acao/description/descriptionMapper.jsx`; status em `acao/detalhes/Detalhes.jsx`. O desfecho de `emitir_nota`, `recalcular_guia`, `recorrencia_nota` e `cancelar_nota` chega como comentário interno no ticket.
- **`TriggerCopilotActionSource`** (`constants/TriggerCopilotActionSource.js`) tem um só valor, `MANUAL`. O app **não dispara** nada com ele: só lê `acao.trigger === 'MANUAL'` no `Detalhes.jsx` para rotular o status com "(criada manualmente)". Quem grava o `trigger` é o zendesk-agents ao registrar a ação manual que o app executou.
- **Sessão**: "Verificar Sessão" faz `POST …/actions/create-session` com `assigneeEmail`, `ticketId`, `conversationId` (da tag `conversationid:`; sem ela a sessão nasce OFF) e `message: ''`. A sessão vale 24 h no zendesk-agents (`session_expires_at` no documento; `sessionValidUntil` em `view/app-container.jsx`). O backend responde 422 com mensagem quando o ticket não tem responsável salvo ou CNPJ (`modules/common/acoes/sessionErrorMessage.js`).
- **Execução**: tudo vai em `POST …/actions/execute` com `{ticket_id, action, action_id?, execute: true|false, args, user}`; `execute: false` é cancelar a ação (com `cancelation_reason`). Envelope `{actions: [...]}` na mesma rota é o lote da aprovação massiva. O BFF troca o `user` pelo e-mail do JWT. Resposta só confirma o recebimento; o resultado vem pelo Firestore e pelo comentário no ticket.

## Regra de plano

**O app não filtra por plano para mostrar abas ou ações.** O único teste de plano no código é a tag `plano:experts` do ticket, em dois lugares:

- `modules/conversa/respostaGerada/RespostaGeradaIA.jsx`: com `message_to_send` (resposta que manda transferir) e `plano:experts`, o editor mostra "Não sei responder com confiança." e o botão Enviar fica desabilitado.
- `modules/conversa/Conversa.jsx`: o "Motivo transferência" só aparece no topo em autopilot com transferência quando o ticket **não** é `plano:experts`.

`constants/groups_ids.js` lista grupos `[BP]` (Básico/Padrão: Certificado Digital, Declarações, Dados de Acesso, Mensalidade, Impostos, Notas Fiscais, Fator R, WhatsApp e Chat) só para escolher o grupo de transbordo (SCC ou FATPAG) na transferência; grupo fora da lista cai no transbordo FATPAG (prd) ou em ids fixos de dev. Não há menção a Multibenefícios no app.

Na prática o público é decidido fora do app: pela instalação/restrição do app no Zendesk e pelo backend (o roteamento do concierge no canais-adk só atende Experts — `empresa.plano` contém "expert"; o experts-nfs só abre card NFEXP para Experts). Ver [[planos-e-funcionalidades]].

## Elegibilidade e procuração e-CAC

- App chama `GET …/actions/experts-nfs/v3/empresa/:cnpj/elegibilidade` (`services/concierge-actions.service.js` `getElegibilidade`), o BFF só repassa (proxy `experts-nfs/*`), e o experts-nfs decide (regra em [[concierge-experts-nfs]]).
- `normalizeEligibility` (`view/app-container.jsx`) lê `response.data.status/motivo/hasEmissorExterior`, a razão social e a procuração em `response.data.data` e normaliza a procuração com `normalizeProcuracaoEcac` (`lib/procuracao-ecac.js`): `possuiProcuracaoEcac` (boolean) e `validadeProcuracaoEcac` (epoch ms, dia lido em UTC). Texto: "-" (desconhecido), "Sem procuração", "Sem data", `dd/mm/aaaa` ou `dd/mm/aaaa (vencida)` (vence no fim do dia).
- Exterior = elegível no nacional **e** `hasEmissorExterior === true` (`lib/eligibility.js`); sem a chave aparece "não disponível".
- ⚠️ **Possível bug**: `normalizeEligibility` lê `data.endereco?.cidade/uf`, mas o experts-nfs devolve o endereço em `data.data.endereco`. Com isso `empresaCidade`/`empresaUf` ficam `null`, e a regra de IM do tomador para prestador de São Paulo (`ActionFormFlow.jsx`, ~linha 403, que usa `empresaCidade`) nunca dispara pelo contexto. Não há spec cobrindo o endereço. Conferir em dev antes de corrigir.

## Chamadas ao BFF (por tela/ação)

Base `baseUrl` (`https://atendimento[-dev].ctbz.com.br`, Kong antigo, ver [[autenticacao-kong-jwt]]) + prefixo `atendimento/zendesk/apps/concierge/api/v1/zendeskapps/concierge/…` (`services/concierge-actions.service.js`):

| Uso | Rota (após o prefixo) | BFF repassa para |
| --- | --- | --- |
| Cabeçalho | `GET actions/experts-nfs/v3/empresa/:cnpj/elegibilidade` | experts-nfs |
| Cabeçalho / município | `GET actions/dados-experts/:cnpj` | experts-service `GET /v1/empresa/:cnpj` |
| Memória | `GET actions/memoria/:cnpj` | aida-memoria `GET /v1/memorias/CNPJ/:cnpj` |
| Sessão | `POST actions/create-session` | zendesk-agents `POST /copilot/actions/session` |
| Executar/cancelar/lote | `POST actions/execute` | zendesk-agents `POST /copilot/actions` |
| Recálculo de guia | `GET actions/recalculo-guia/{guias,datas,simulacao}?ticket_id=` | zendesk-agents `/copilot/actions/recalculo-guia/*` (CNPJ é o da sessão) |
| Emitir NF | `GET actions/experts-nfs/v3/tomador/:cnpj`, `POST …/v3/emissor/atividades/resumo-impostos`, `GET …/v3/emissor/lookup/{address/:cep,currency-quotation/:moeda/:data,paises,moedas}`, `GET …/v3/emissor/atividades/codigo-municipal/local-prestacao`, `GET actions/jornada-tributaria-completa/:cnpj`, `GET actions/cindop/:cod/:nbs` | experts-nfs |
| Cancelar NF | `GET actions/experts-nfs/v3/emissor/cancelamento/:cnpj` | experts-nfs |
| PDF NF | `GET actions/experts-nfs/v3/notas-fiscais/plataforma/:cnpj[/:id]?start_month…` | experts-nfs |
| Recorrência | `POST actions/experts-nfs/v1/notas-recorrentes/:cnpj` e `…/notas-disponiveis/:cnpj?limit&offset` (corpo `{searchKey:''}`, o proxy descarta corpo vazio) | experts-nfs |
| Copibook | `POST consultor/mensagens`, `GET consultor/acesso`, `GET consultor/conversas/:ticketId` | zendesk-agents `/copilot/consultor/*` |
| Telemetria | `POST actions/events` | Pub/Sub `zendeskapps-events-frontends` |

Fora do concierge do BFF: `services/concierge.service.js` chama `atendimento/zendesk/apps/aida/concierge/{copy-message,ticket-visualizado,reprocessar,transferir,cancelar-envio-automatico,pausar-envio-automatico,feedback}`, que o Kong manda para o `aida-back` (service `backend-aida`, `URL_CONTABILIZEI_AIDA`, `allow_paths: /concierge`). `services/dados-cliente.service.js` usa `apps/fila-atendimento/…/login` (token custom do Firebase) e `…/user` (token para a extensão web, ver Pontos de atenção) e `app/dados-cliente/metrics`; `services/debug.service.js` chama `/debug/api/v2/debug/headers` só para logar o JWT no console.

## Autenticação

`lib/auth-rest-client.js`: `client.request` com `secure: true` e `jwt` HS256 assinado pelo proxy do ZAF com `{{setting.jwtSecretKey}}`, claims `iss` (= `jwtIss` `2a7ed7a5-…`), `sub` (id do usuário), `email`, `role`, validade 3600 s; headers `x-ticket-id`, `x-atendimento-id`, `x-cloud-trace-context`. Com `env=localhost` não assina: usa o token do `localStorage` `jwt-token-zendesk`, `secure: false`, e manda `x-zendesk-user-id`/`x-zendesk-user-role`. Timeout 60 s, mas o proxy do ZAF corta em ~30 s ([[proxy-zaf-limite-30s]]).

## Firestore (projeto `contabilizei-crm[-dev]`)

Login com token custom (`lib/firebase-client.js`). Coleções lidas: `concierge_sugestoes/{ticketId}` (cópia enxuta da AIDA, gravada pelo aida-back), `copilot_actions` (`ticket_id ==`), `copilot_warnings` (todos, filtra `closed_at` nulo), `consultor_copybook/{mensagem_id}` (resposta do Consultor). Grava `FCMTokens/{assigneeId}` (push).

## Parâmetros do app (manifest)

`env` (localhost/dev/prd), `baseUrl`, `jwtSecretKey` (seguro), `jwtIss`, `firebaseApiKey`, `firebaseAuthDomain`, `firebaseProjectId`, `firebaseStorageBucket`, `firebaseMessagingSenderId`, `firebaseAppId`, `firebaseMeasurementId` (opcional), `firebaseVapidKey`. Valores por ambiente nos templates do zcli; segredos na UI do GitLab ([[subir-secrets-em-apps-zendesk]]).

## Telemetria

`services/telemetry.service.js` + catálogo fechado `constants/telemetry-events.js` (`copilot.<superfície>.<coisa>[.<detalhe>]`): clique por `data-telemetry` (listener delegado em captura) e `track()` imperativo; lote de 10 ou a cada 15 s, flush no `app.deactivated`, fila de 100, 1 retentativa. Envio em `POST actions/events`; o BFF publica cada evento no tópico `zendeskapps-events-frontends` (`app: 'copilot'`, `created_at` = `occurred_at` do cliente), que vai por subscription para o BigQuery `contabilizei-dataflow.dw_atendimento_zendesk.zendeskapps_events_frontend` (dev: `contabilizei-dataflow-teste`).

## Pontos de atenção

- `enviarTokenAppParaExtensaoWeb` (`services/dados-cliente.service.js`) loga o token do usuário no console e faz `window.parent.postMessage(..., '*')`; `app.jsx` também loga o JWT (`>> JWT`). Vale avaliar com a skill `security-audit`.
- Flags: nenhuma (o `configcat-js` está no `package.json`, mas não é importado). O que liga/desliga é o `enabled` do catálogo de ações (exige deploy) e a liberação do Copibook.

## Relacionadas

[[rodar-e-testar-zendeskapp-concierge]] · [[dependencias-zendeskapp-concierge]] · [[concierge-atendimento-zendesk]] · [[concierge-experts-nfs]] · [[concierge-bots-api]] · [[visao-geral-canais-certificado-digital]] · [[ecossistema-concierge]] · [[planos-e-funcionalidades]]
