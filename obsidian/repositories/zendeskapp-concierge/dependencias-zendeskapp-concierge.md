---
name: dependencias-zendeskapp-concierge
description: "Dependências do zendeskapp-concierge: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - zendeskapp-concierge
repositorio: zendeskapp-concierge
---

# Dependências do zendeskapp-concierge

O que o `zendeskapp-concierge` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

## Consome

### Repositórios internos

- [[_atendimento-zendesk-indice|atendimento-zendesk]] (BFF, pelo Kong antigo `atendimento[-dev].ctbz.com.br`, service `backend-zendesk-apps-concierge`, `allow_paths /api/v1/zendeskapps/concierge/.*`): `POST …/zendeskapps/concierge/actions/{execute,create-session,events}`, `GET …/actions/{dados-experts/:cnpj,memoria/:cnpj,jornada-tributaria-completa/:cnpj,cindop/:cod/:nbs,recalculo-guia/{guias,datas,simulacao}}`, `ALL …/actions/experts-nfs/*` (proxy) e `…/zendeskapps/concierge/consultor/{mensagens,acesso,conversas/:ticketId}` — por `src/javascripts/services/concierge-actions.service.js` ([[concierge-atendimento-zendesk]])
- `experts-nfs`, indireto pelo proxy do BFF: `GET /v3/empresa/:cnpj/elegibilidade`, `GET /v3/tomador/:cnpjEmissor`, `POST /v3/emissor/atividades/resumo-impostos`, `GET /v3/emissor/atividades/codigo-municipal/local-prestacao`, `GET /v3/emissor/lookup/{address/:cep,currency-quotation/:moeda/:date,paises,moedas}`, `GET /v3/emissor/cancelamento/:cnpj`, `GET /v3/notas-fiscais/plataforma/:cnpj[/:id]`, `POST /v1/notas-recorrentes/:cnpj` e `/v1/notas-recorrentes/notas-disponiveis/:cnpj` — por `src/javascripts/services/concierge-actions.service.js` ([[concierge-experts-nfs]])
- `aida-back`, pelo Kong (service `backend-aida`, `allow_paths /concierge`): `POST /concierge/{copy-message,ticket-visualizado,reprocessar,transferir,cancelar-envio-automatico,pausar-envio-automatico,feedback}` — por `src/javascripts/services/concierge.service.js`
- `atendimento-zendesk` (outros apps do BFF): `POST atendimento/zendesk/apps/fila-atendimento/api/v1/atendimento/zendesk/fila-atendimento/login` (token custom do Firebase) e `GET …/fila-atendimento/user`, `GET atendimento/zendesk/app/dados-cliente/metrics` — por `src/javascripts/services/dados-cliente.service.js`

### Libs internas

_Nenhuma._

### Infra GCP

- Firestore do `contabilizei-crm[-dev]` (Firebase): lê `concierge_sugestoes/{ticketId}` (gravado pelo aida-back), `copilot_actions` (`ticket_id ==`, gravado pelo zendesk-agents), `copilot_warnings`, `consultor_copybook/{mensagem_id}`; grava `FCMTokens/{assigneeId}` — por `src/javascripts/view/app-container.jsx`, `src/javascripts/modules/consultor/aguardarRespostaConsultor.js`, `src/javascripts/lib/firebase-client.js`

### Bancos e dados

_Nenhum direto (telemetria chega ao BigQuery pelo BFF)._

### Terceiros

- Zendesk ZAF SDK 2.0 (`client.request` com proxy seguro e JWT, `ticket.sendMessage`, `ticket.comment.appendText`) — `src/javascripts/lib/auth-rest-client.js`, `modules/conversa/respostaGerada/RespostaGeradaIA.jsx`
- Firebase Auth/Firestore/Messaging — `src/javascripts/lib/firebase-client.js`

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

_Ninguém: é a ponta (UI)._ Contratos que ele **lê** de outros e que quebram a tela se mudarem: o documento `copilot_actions` (campos `actions[].status/action/args/trigger`, `session_id`, `session_expires_at`, `session_cnpj`) do zendesk-agents e o envelope da elegibilidade v3 do experts-nfs (`data.status/motivo/hasEmissorExterior/data.{razaoSocial,possuiProcuracaoEcac,validadeProcuracaoEcac}`).

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-11-19 sobre `master` @ `579200a` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

- `experts-nfs` (39×): `src/javascripts/constants/currencies.js:3`, `src/javascripts/modules/common/acoes/Acoes.jsx:537`, `src/javascripts/modules/common/acoes/acao/detalhes/Detalhes.jsx:138`
- `zendesk-agents` (17×): `src/javascripts/contexts/session-emissor.js:4`, `src/javascripts/modules/common/acoes/acao/detalhes/Detalhes.jsx:139`, `src/javascripts/modules/common/acoes/actionErrorMessage.js:4`
- `atendimento-zendesk` (2×): `src/javascripts/modules/common/acoes/bulk-approve/loteResponseError.js:24`, `src/javascripts/services/dados-cliente.service.js:33`
- `contabilizei-front` (1×): `src/javascripts/lib/validacaoCaracteres.js:5`
- `contabilizei-front-vue` (1×): `src/javascripts/lib/validacaoCaracteres.js:5`
- `aida-back` (1×): `src/javascripts/view/app-container.jsx:21`

### Repositórios que citam este

- `atendimento-zendesk` (12×): `src/domain/zendeskapps/concierge/actions/zendeskapp-concierge-actions.controller.ts:5`, `src/domain/zendeskapps/concierge/actions/zendeskapp-concierge-actions.module.ts:1`, `src/domain/zendeskapps/concierge/consultor/zendeskapp-concierge-consultor.controller.ts:18`

### No grafo manual ([[grafo-chamadas-canais]])

- Consome: `atendimento-zendesk` (BFF)

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

_Nenhum recurso do catálogo citado._

### Bancos e dados

_Nenhum driver ou dataset achado._

### Terceiros

- Firebase: `firebase`
- Zendesk: `assets.zendesk.com` em `src/templates/iframe.html:12`

<!-- deps:auto:fim -->
