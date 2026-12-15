---
name: concierge-atendimento-zendesk
description: "Módulo concierge do atendimento-zendesk (BFF do zendeskapp-concierge): rotas zendeskapps/concierge/actions e /consultor, guard ZendeskAppsGuard, repasses para zendesk-agents, experts-nfs (proxy aberto experts-nfs/*), experts-service, aida-memoria e bots-api, telemetria no Pub/Sub, timeouts, e como testar essas rotas (jest focado, Bruno, curl com JWT)"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - concierge
  - zendesk-apps
repositorio: atendimento-zendesk
criado_em: 2026-12-14
retrato: "atendimento-zendesk master 8b73d268b"
---

# atendimento-zendesk: módulo concierge

O BFF do [[visao-geral-zendeskapp-concierge|zendeskapp-concierge]]. Fica em `src/domain/zendeskapps/concierge/` (`ZendeskAppConciergeModule` = módulos `actions` e `consultor`) e roda no deployment web (`atendimento-zendesk-web`, GKE `crm-dev`/`crm`; deploy em [[deploy-dev-e-prd]]). Ecossistema em [[ecossistema-concierge]].

## Como a chamada chega

App → proxy do ZAF (assina JWT HS256) → Kong antigo `atendimento[-dev].ctbz.com.br`, service `backend-zendesk-apps-concierge` (`strip_path`, `header-validation` de `x-zendesk-user-id`/`x-zendesk-user-role`, `jwt` do consumer `zendeskapp`, `kong-path-allow` `/api/v1/zendeskapps/concierge/.*`, rate limit; `config/kong-template-<env>.yaml` do GitLab `atendimento-api-gateway`) → `/api/v1/zendeskapps/concierge/...` no BFF. Detalhes em [[autenticacao-kong-jwt]].

`ZendeskAppsGuard` (`src/infra/auth/zendesk-apps/zendesk-apps.guard.ts`) em todas as rotas: exige `Authorization: Bearer`, `x-zendesk-user-id` e `x-zendesk-user-role`, **decodifica o JWT sem conferir a assinatura** (confia no Kong) e exige `payload.sub === x-zendesk-user-id` (string). Coloca o payload em `request.user`.

## Rotas (`actions/zendeskapp-concierge-actions.controller.ts`, prefixo `zendeskapps/concierge/actions`)

| Rota | Para onde | Observação |
| --- | --- | --- |
| `POST execute` | zendesk-agents `POST /copilot/actions` | objeto solto = 1 ação; `{actions:[…]}` = lote. `comAprovadorDoToken` troca o `user` (de cada ação) pelo e-mail do JWT. Erro do upstream **não vira status de erro**: o usecase devolve 200 com `{...dto, error}` |
| `POST create-session` | zendesk-agents `POST /copilot/actions/session` | 422 do upstream (sem responsável/CNPJ) é repassado com o corpo |
| `GET recalculo-guia/guias`, `…/datas`, `…/simulacao` (`ticket_id`, `id_guia`, `novo_vencimento`) | zendesk-agents `GET /copilot/actions/recalculo-guia/*` | 422 (ticket sem sessão) repassado; antes virava 500 |
| `GET dados-experts/:cnpj` | experts-service `GET /v1/empresa/:cnpj` (`client_id`/`access_token`) | 404 → `NotFoundException` |
| `GET memoria/:cnpj` | aida-memoria `GET /v1/memorias/CNPJ/:cnpj` (Bearer `APP_SERVICES_AIDA_MEMORIA_TOKEN`) | 404 e 400 viram 200 `{memoria_consolidada: null}`; outros → 502 |
| `GET jornada-tributaria-completa/:cnpj?isExportacao` | experts-nfs `GET /v3/emissor/atividades/jornada-tributaria/:cnpj` | |
| `GET cindop/:codigoTributario/:nbs?isExportacao` | experts-nfs `GET /v3/emissor/atividades/cindop/:cod/:nbs` | |
| `GET cnae-anexo-aliquota/:cnpj` | bots-api `GET /shared/v1/empresa/list-cnaes-nbs/:cnpj` | erro vira `[]`; **o app atual não chama esta rota** |
| `POST events` | Pub/Sub `zendeskapps-events-frontends` (projeto `contabilizei-crm[-dev]`) | 204; um publish por evento (`event_name`, `created_at` = `occurred_at`, `app: 'copilot'`, `email`, `ticket_id`); vai ao BigQuery `dw_atendimento_zendesk.zendeskapps_events_frontend` |
| `ALL experts-nfs/*` | experts-nfs (qualquer método e caminho) | proxy em stream, ver abaixo |

Consultor (`consultor/zendeskapp-concierge-consultor.controller.ts`, prefixo `zendeskapps/concierge/consultor`): `POST mensagens` (202; acrescenta `assessor_id`/`assessor_email` do JWT; zendesk-agents `POST /copilot/consultor/messages`, timeout 20 s; não loga o texto), `GET acesso` (zendesk-agents `GET /copilot/consultor/acesso?email=` com o e-mail do JWT), `GET conversas/:ticketId` (`GET /copilot/consultor/tickets/:id/conversas?email=`, só admin).

## Proxy `experts-nfs/*`

- Destino `https://experts-nfs-${GCP_EXPERTS_CLOUD_RUN_ID}-uc.a.run.app` (`src/infra/clients/experts-nfs/experts-nfs.client.ts`), com ID token do Google em cache (`getAuthHeaders`). Repassa os headers de entrada (troca `Authorization` e `host`), a query e o corpo **só se não for vazio** (por isso o app manda `{searchKey:''}` nas leituras POST de recorrência).
- Timeout 55 s (`EXPERTS_NFS_TIMEOUT_MS`): o back-worker já ficou 20–46 s em `/experts/dados-empresa`; fica abaixo dos 60 s do app (mas o proxy do ZAF corta em ~30 s, [[proxy-zaf-limite-30s]]). Timeout → 504, falha de conexão → 502, status do upstream repassado como veio.
- ⚠️ **Proxy aberto**: o allowlist do Kong cobre `/api/v1/zendeskapps/concierge/.*`, então qualquer portador do JWT de app chega a **qualquer** rota do experts-nfs, com qualquer verbo, com a identidade de serviço do BFF (ex: `POST v3/emissor/emitir` direto, sem passar pelo zendesk-agents e pela revisão da ação). O padrão do time pede uma rota por permissão ([[permissao-por-consumer-no-kong]]); vale restringir os caminhos usados pelo app.

## Upstreams e config

`src/infra/config/env-to-config.ts` / `env.schema.ts`: `APP_SERVICES_ZENDESK_AGENTS_URL` (+ `…_X_CTBZ_API_GATEWAY_TOKEN`; em dev era `https://api-dev.contabilizei.com.br/zendesk-agents`, pelo `environments/_deprecated/config-dev.json`), `GCP_EXPERTS_CLOUD_RUN_ID` (dev `uzyfdfmsca`, prd `gky3vljvwq`, pelas URLs do Cloud Run), `APP_SERVICES_EXPERTS_SERVICE_URL`, `APP_SERVICES_AIDA_MEMORIA_URL`/`_TOKEN`, `APP_SERVICES_BOTS_API_URL`/`_X_CTBZ_API_GATEWAY_TOKEN`. Não há flag do concierge no BFF.

## Outras ligações com o concierge

- As rotas `atendimento/zendesk/apps/aida/concierge/*` que o app usa (copiar, transferir, reprocessar, envio automático, feedback, ticket visualizado) **não** são do BFF: o Kong as manda ao `aida-back` (service `backend-aida`).
- O app usa ainda `apps/fila-atendimento/…/login` (token custom do Firebase) e `…/user` (`src/domain/fila-atendimento/controllers/fila-atendimento/fila-atendimento.controller.ts`).
- Fora do app, o BFF usa o experts-nfs no fluxo de NF do bot do WhatsApp da Ultimate (`src/domain/bots/whatsapp/experts/fluxo-notafiscal/services/buscar-elegibilidade.service.ts`, `GET /v1/emissor/elegibilidade/:cnpj`, rota legada, não a v3) e nos workers de transferência e diagnóstico.

## Testar

- **Unitários do módulo** (no clone/worktree com deps, ver [[repositories/atendimento-zendesk/install-local|install-local]] e [[repositories/atendimento-zendesk/testes-em-worktree|testes-em-worktree]]):
  `node_modules/.bin/jest --maxWorkers=25% --coverage=false --testPathPattern 'zendeskapps/concierge|clients/zendesk-agents|clients/experts-nfs'` → **10 suítes, 132 testes passaram** (snapshot do master 8b73d268b, 2026-12-14, ~3 s). Passar os caminhos como argumento posicional **não** filtrou: o jest rodou as 999 suítes (25 falharam, todas fora do concierge: workers de tickets, desconexão, encerramento automático etc., já conhecidas em [[repositories/atendimento-zendesk/testes-em-worktree|testes-em-worktree]]). O e2e do `WebModule` pega erro de injeção de módulo novo.
- **Bruno**: `docs/bruno/web_v1/zendeskapps/concierge/` (`execute-action`, `get-memoria`, `get-cnae-anexo-aliquota`), env `local` (`http://localhost:8080`), `dev kong`, `dev heimdall`, `prod`. A coleção manda `x-ctbz-api-gateway-token`, `client_id` e `access_token`, mas **não** o `Authorization` Bearer nem os `x-zendesk-user-*` que o guard exige: acrescentar à mão. Faltam no Bruno as rotas de sessão, recálculo, dados-experts, consultor, events e o proxy.
- **Local** (`pnpm web:dev`, porta 8080): como o guard não confere a assinatura, qualquer JWT de 3 partes com `sub` (string) e `email` passa, desde que `x-zendesk-user-id` = `sub`. Ex.: `GET http://localhost:8080/api/v1/zendeskapps/concierge/actions/experts-nfs/v3/empresa/12996446000105/elegibilidade` com `Authorization: Bearer <jwt>`, `x-zendesk-user-id: 1`, `x-zendesk-user-role: agent`. As chamadas saem para os upstreams configurados no `.env` (usar os de dev). ⚠️ O `docs/configuracao-ambiente.md` manda `cp .env.example .env`, mas não há `.env.example` na raiz do master 8b73d268b.
- **Dev pelo Kong**: JWT HS256 assinado com o secret do consumer `zendeskapp` e `iss` = `2a7ed7a5-…` em `https://atendimento-dev.ctbz.com.br/atendimento/zendesk/apps/concierge/api/v1/zendeskapps/concierge/...` (receita em [[autenticacao-kong-jwt]]). Leituras (elegibilidade, dados-experts, memória, acesso do consultor) são seguras; `execute` e `create-session` criam estado no zendesk-agents e podem emitir/cancelar nota.

## Relacionadas

[[visao-geral-zendeskapp-concierge]] · [[concierge-experts-nfs]] · [[concierge-bots-api]] · [[dependencias-atendimento-zendesk]] · [[ecossistema-concierge]]
