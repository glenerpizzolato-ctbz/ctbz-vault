---
name: concierge-bots-api
description: "O que o bots-api faz pelo concierge: rotas shared usadas pelo agente concierge_experts do canais-adk (empresa/plano, horário EXPERTS, flags por empresa com allow_concierge_experts_cd) e a rota list-cnaes-nbs do BFF que o app não usa mais; não há tela de gestão do concierge no bots-api; como testar essas rotas"
metadata:
  type: reference
tags:
  - bots-api
  - concierge
repositorio: bots-api
criado_em: 2026-12-14
retrato: "bots-api master 54fff17; canais-adk e atendimento-zendesk (8b73d268b) conferidos como consumidores"
---

# bots-api pelo concierge

O bots-api não tem rota "do concierge": o que o concierge usa são as rotas genéricas `shared/…` (zezu-core/Fastify), chamadas pelo agente `concierge_experts` do canais-adk e, numa rota, pelo BFF. Ecossistema em [[ecossistema-concierge]].

## Rotas usadas

| Rota | Quem chama | Para quê |
| --- | --- | --- |
| `GET /shared/v1/empresa/:cnpj?env=` | canais-adk (hook do concierge antes do agente) | dados da empresa no Datastore do ctbzapp (`env` padrão `prd` em prd e `dev03` fora; DAO em `src/shared/empresa/dao/ctbzapp/empresa.dao.ts`), com `plano` = `pagtoPlano.categoria` e nome do município; cache 1 h na chave `empresa:<cnpj>`; 404 com corpo `null` se não achar. O canais-adk decide o público por `isExperts` (plano contém "expert", regra D38 em `docs/concierge-experts.md` do canais-adk) |
| `GET /shared/v1/business-hours/EXPERTS/status` | canais-adk | se o atendimento humano Experts está aberto (transbordo) |
| `GET /shared/v2/flags-empresas/:cnpj` | canais-adk (timeout 1,5 s) | flags da empresa; `allow_concierge_experts_cd` libera a skill de certificado digital (`src/domain/feature-flags/cd-skill.switch.ts` do canais-adk), que chama o [[visao-geral-canais-certificado-digital|canais-certificado-digital]] |
| `GET /shared/v1/empresa/list-cnaes-nbs/:cnpj` | atendimento-zendesk (`GET …/zendeskapps/concierge/actions/cnae-anexo-aliquota/:cnpj`) | CNAEs da empresa (notasworker) com NBS (codigos-tributarios), cache 1 h em `src/shared/empresa/service/notasfiscais.service.ts`. **O app atual não chama** a rota do BFF |

Cliente no canais-adk: `src/infra/clients/bots-api/bots-api.client.ts` (`BOTS_API_URL`, header `x-ctbz-api-gateway-token` com `BOTS_API_KEY`). No BFF: `APP_SERVICES_BOTS_API_URL` + token do gateway. O zendesk-agents não chama rotas `shared/` (busca no clone de 2026-09).

Rotas de flags para ligar o CD numa empresa: `POST/DELETE /shared/v1/flags-empresas/:cnpj/:flag` e as de lote `shared/v2/flags-empresas/bulk/:flag`, `by-flag/:flag`. Pelo padrão do time, a escrita fica com consumer próprio no Kong ([[bots-api-kong-permissoes]]).

## Tela de gestão

Não existe tela do concierge no bots-api. O que se gerencia em tela:

- Liberação do Copibook (Consultor) do app: **Controle Copilot** do supervisor no `aida-front` (`/supervisor/copilot-control`, pela base de conhecimento; não conferido no código), que grava no zendesk-agents.
- Horário Experts: `experts-admin` → `/bff/shared/v1/business-hours/*` do bots-api (já em [[dependencias-bots-api]]).
- Flags por empresa: sem tela conferida; pela API acima.
- O `atendimento-canais-admin` tem o domínio `src/server/domains/agents-nf-concierge` (painel em BigQuery), não aprofundado.

## Testar

- Instalar no snapshot: `CI=true npm_config_userconfig=<npmrc temporário com token> npx -y pnpm@11.1.3 install --frozen-lockfile` (o `.npmrc` do repo não tem token, ver [[docker-build-local]]).
- `npx vitest --run --no-coverage src/shared/empresa src/shared/flags src/shared/business_hours` → **30 arquivos, 347 testes passaram** (2026-12-14). `npx tsc --noEmit` → ok.
- Bruno: `docs/bruno/shared/` tem `zendesk`, `business-hours` e flags; **não há `.bru` de `shared/empresa`**. Dev: `https://api-dev.contabilizei.com.br/bots-api` com o token `DECK_BRUNO_EXPERTS_TO_BOTS_API_dev` do `.env` do `docs/bruno`. Exemplo: `GET {{base_url}}/shared/v1/empresa/12996446000105` (empresa de teste do time). Lembrar que o gateway só deixa passar o que o consumer tem liberado ([[testar-permissoes-por-consumer]]).
- Prd: só leitura; não ligar flag em empresa real sem pedido.

## Relacionadas

[[dependencias-bots-api]] · [[concierge-atendimento-zendesk]] · [[visao-geral-canais-certificado-digital]] · [[ecossistema-concierge]] · [[planos-e-funcionalidades]]
