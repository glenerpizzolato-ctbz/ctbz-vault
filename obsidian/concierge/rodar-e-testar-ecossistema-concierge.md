---
name: rodar-e-testar-ecossistema-concierge
description: "Hub de como rodar localmente e testar cada repositório e cada fluxo do ecossistema Concierge/Copilot (canais-adk, zendesk-agents, aida-back, zendeskapp-concierge, atendimento-zendesk, experts-nfs, bots-api, canais-certificado-digital), com o resultado real das suítes em 14/12/2026, massa de teste e cuidados"
metadata:
  type: reference
tags:
  - concierge
  - testes
fonte: "execução real nas masters de 14/12/2026; detalhes em cada nota rodar-e-testar-* dos repositórios"
atualizado_em: 2026-12-14
---

# Rodar e testar o ecossistema Concierge

Cada repositório tem a receita completa na própria nota; aqui fica o mapa e o que foi rodado de verdade. Contexto em [[ecossistema-concierge]].

## Antes de tudo

- **Registry npm privado** (`@contabilizei-private`): todos os repositórios Node pedem token do Artifact Registry. Use um npmrc temporário com `gcloud auth print-access-token` (receita em [[rodar-e-testar-zendesk-agents]]). **Não** use `npx google-artifactregistry-auth --credential-config ~/.npmrc` nem o alias `gcloud-private` do dotfiles: o `~/.npmrc` é symlink de `~/dotfiles/.config/.npmrc` (versionado) e o token cai no git.
- **gcloud ADC** (`gcloud auth application-default login`): Firestore, Pub/Sub, Vertex e ID tokens para Cloud Run de dev.
- **Segredos** dos `.env` ficam no Passbolt ou nas variáveis do GitLab; nenhum repo traz `.env` completo.
- **Massa de teste**: a empresa de teste do time é `12996446000105` (`EXPERT_ESSENCIAL`, Curitiba). No exemplo salvo no Bruno do experts-nfs ela vinha `INELEGIVEL` por `CIDADE_INDISPONIVEL`: confira a elegibilidade antes de testar emissão. É também a empresa fixa do cenário de teste do canais-certificado-digital.
- **Efeitos reais**: emitir/cancelar NF, recálculo de guia, `TICKET_UPDATE` com ticket real e o cenário do CD mexem em dado de verdade do ambiente apontado. Em prd, só leitura.

## Por repositório

| Repositório | Gate local (o que o CI roda) | Resultado em 14/12/2026 | Rodar local | Nota |
| --- | --- | --- | --- | --- |
| `canais-adk` | `pnpm run typecheck`, `pnpm run lint:check`, `pnpm run test:coverage` (limiar 90%) | 4.406 testes ok sem cobertura; `test:coverage` com 1 timeout instável (`conducao-resumo.spec.ts`); integração 16/18 (suíte defasada, fora do CI) | `pnpm dev` com `.env` mínimo de dev + Postgres; dev UI em `/`; `pnpm run proxy` fala com o `canais-adk-dev` | [[rodar-e-testar-canais-adk]] |
| `zendesk-agents` | `pnpm typecheck`, `pnpm lint`, `pnpm test:coverage` | 2.781 testes ok, cobertura 99,97%; copilot 741 ok; integração 93/99 (3 falhas em `copilot-actions-trigger.spec.ts`, spec defasado do debounce) | `docker compose up -d` (Postgres, emulador Pub/Sub, Redis 6379 fixo) + `pnpm db:migrate` + `pnpm dev`. **Nunca sem o emulador** (roubaria mensagens do pod de dev) | [[rodar-e-testar-zendesk-agents]], [[copilot-actions]] |
| `aida-back` | `make test`, `ruff check .`, `ruff format --check .` | módulo concierge: 3.131 ok, 4 skipped; ruff limpo | `uv sync --extra dev`, Redis sem senha em Docker, `python3 subir_local.py`; Bruno `docs/bruno/concierge` | [[rodar-e-testar-aida-back]] |
| `zendeskapp-concierge` | `npx vitest run`, `npm run lint:ci`, `npm run build:dev` | 1.664 ok; lint e build ok (precisou `npm ci`) | `npm run watch` + `npm run start:dev` e ticket de dev com `?zcli_apps=true`; JWT em `localStorage['jwt-token-zendesk']` | [[rodar-e-testar-zendeskapp-concierge]] |
| `atendimento-zendesk` (BFF) | jest com `--testPathPattern 'zendeskapps/concierge\|clients/zendesk-agents\|clients/experts-nfs'` | 132 ok (a suíte inteira tem 25 falhas conhecidas fora do concierge) | `pnpm web:dev` (8080); Bruno `docs/bruno/web_v1/zendeskapps/concierge` | [[concierge-atendimento-zendesk]] |
| `experts-nfs` | `npx vitest --run`, `npx tsc --noEmit` | 3.125 ok; typecheck ok | `pnpm dev` com `.env` do Passbolt | [[concierge-experts-nfs]] |
| `bots-api` | `vitest --run`, `tsc --noEmit` | recorte empresa/flags/business_hours: 347 ok | Bruno `docs/bruno/shared` em dev | [[concierge-bots-api]] |
| `canais-certificado-digital` | `pnpm test`, `pnpm typecheck`, `pnpm lint:check`, `pnpm arch:check` | 747 ok; resto ok | `pnpm dev` (8080); coleção Bruno em `api/`; cenário de teste com `CENARIO_TESTE_ENABLED` | [[rodar-e-testar-canais-certificado-digital]] |

## Por fluxo

| Fluxo | Caminho mais barato | Ponta a ponta |
| --- | --- | --- |
| Triagem do Concierge (`concierge_experts`) | canais-adk local, dev UI ou `curl` em `/apps/concierge_experts/...` + `/v2/agents/concierge_experts`; sem `ZENDESK_AGENTS_URL` use `PLATFORM_ACTIONS_DISABLED=true`. Não ponha `user_ticket_id` real | WhatsApp de teste com empresa de dev que tenha `allow_concierge_experts` (tela `/bots/flags` do admin de dev) → grupo Concierge de dev (`29041744154012`) |
| Emitir / cancelar NF pelo Concierge | `notas_fiscais_v3_nacional` ou subagente via canais-adk local contra experts-nfs de dev; cancelar exige `CANCEL_NF_*` | WhatsApp de teste; pare antes do "sim" se não quiser emitir |
| Recálculo de guia | canais-adk com zendesk-agents (MCP `platform-actions`) | app → Impostos → Recalcular guia |
| Certificado digital | canais-certificado-digital com o cenário de teste ligado para `12996446000105` | WhatsApp com `allow_concierge_experts_cd` (gravar **sem telefone**) e `CD_SKILL_*` |
| Copilot (sugestão de resposta) | canais-adk `copilot` (state do Bruno `docs/bruno/copilot`); no aida-back o simulador **nunca** escolhe o copilot Experts | Ticket real de dev com responsável em modo copilot na `ai_flag` (Controle Copilot do aida-front) |
| Copilot actions | zendesk-agents local: publicar `aida-classifier-classification-event` (atributo `category=NOTA FISCAL`) no emulador ou `POST /copilot/actions/session` | App → Central de Ações → Verificar Sessão; responsável com `ai_flag.actions=true` |
| Aviso de procuração (PRD-179479) | ver [[proposta-procuracao-prd-179479]] | — |
