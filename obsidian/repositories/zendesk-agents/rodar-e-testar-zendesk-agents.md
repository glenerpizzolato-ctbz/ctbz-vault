---
name: rodar-e-testar-zendesk-agents
description: "Como instalar, testar (unitário, integração, e2e) e rodar o zendesk-agents localmente, com o resultado real de 2026-12-14; como simular mensagem de cliente e evento de ticket no emulador do Pub/Sub e como disparar as copilot actions local e em dev"
metadata:
  type: reference
tags:
  - zendesk-agents
  - copilot
  - testes
  - rodar-local
repositorio: zendesk-agents
retrato: "master 6322301 (2026-12-14)"
---

# Rodar e testar o zendesk-agents

Rodado em 2026-12-14 no clone `~/repositories/ctbz_experts_atendimento-canais_zendesk-agents` (`master` @ `6322301`), Node `v22.19.0`, pnpm `11.10.0`. Armadilhas em [[armadilhas-zendesk-agents]]; o que cada fluxo faz em [[visao-geral-zendesk-agents]] e [[copilot-actions]].

## Resultado real (2026-12-14)

| Comando | Resultado | Tempo |
| --- | --- | --- |
| `pnpm install --frozen-lockfile` (com npmrc temporário, abaixo) | ok, 920 pacotes | 16 s |
| `pnpm typecheck` | ok | 43 s |
| `pnpm lint` | ok, sem erros | 58 s |
| `pnpm test:coverage` (o que o CI roda) | **279 arquivos, 2781 testes, todos passaram**; cobertura 99,97% linhas / 99,8% branches / 100% funções (threshold 90%) | 26 s |
| `NODE_ENV=test pnpm vitest run src/modules/copilot src/consumers/copilot` | 77 arquivos, 741 testes, todos passaram | 5 s |
| `pnpm test:integration` (docker/testcontainers, não roda no CI) | 10 arquivos, 99 testes: **93 passaram, 3 falharam, 3 pulados** (knowledge-book sem `rg` configurado) | 7 min 25 s |
| `pnpm test:e2e` | **não rodado**: escreve no Firestore de dev e depende de `GUIAS_AUTH_TOKEN`/IP liberado | |
| `pnpm dev` | **não rodado**: portas 3000 e 6379 ocupadas por containers de outro projeto e faltava `.env` com segredos | |

As 3 falhas da integração são todas em `tests/integration/copilot-actions-trigger.spec.ts` (último commit no arquivo: 2026-10-07): "a customer reply within the minute runs once...", "an attendant line sent while a run is in flight survives it..." (`expected 12000 to be 60000`) e "attendant and customer lines handled at once by two pods leave a single run" (timeout). O spec espera o run de fallback em `CONTEXT_MESSAGE_FALLBACK_DELAY_MS` (60 s), mas o código atual agenda a mensagem do copilot pela janela de rajada do debounce (`quietMs` 12 s, `src/modules/agents/orchestration/usecase/on-user-message/index.ts`, método do fallback do copilot): o spec ficou para trás quando o debounce do copilot mudou, e como a integração não roda no CI ninguém viu. Não é regressão do `master` nos unitários (todos verdes).

## Pré-requisitos

- Node 22, pnpm (o `packageManager` não está fixado; 11.x funcionou), Docker (integração/e2e e compose), `gcloud auth application-default login` (Firestore de dev, Vertex), VPN só para `kubectl` nos clusters privados.
- `.env` a partir do `.env.example`; segredos no Passbolt, pasta `CRM • dotenvs local`. Para dev: `GCLOUD_PROJECT=contabilizei-crm-dev`, `CANAIS_ADK_URL=https://canais-adk-dev-410826691463.us-central1.run.app`, `API_GATEWAY_URL=https://api-dev.contabilizei.com.br`, chaves `API_KEY_*`, `REDIS_HOST`, `DATABASE_URL`, `PUBSUB_ENDPOINT=0.0.0.0:8681`.

## Instalar

O `.npmrc` do repo aponta `@contabilizei-private` para o Artifact Registry sem token. Gere um npmrc temporário com o token do `gcloud`, sem gravar nada no `~/.npmrc` (ele é symlink do `~/dotfiles/.config/.npmrc`, versionado: um token gravado ali acaba no git):

```bash
cd ~/repositories/ctbz_experts_atendimento-canais_zendesk-agents
umask 077; TMP=$(mktemp)
{ grep -v _authToken ~/.npmrc; echo "//us-central1-npm.pkg.dev/contabilizei-tools-production/npm/:_authToken=$(gcloud auth print-access-token)"; } > "$TMP"
npm_config_userconfig="$TMP" pnpm install --frozen-lockfile; rm -f "$TMP"
```

## Testes

```bash
pnpm test                 # unitários (NODE_ENV=test vitest run --typecheck)
pnpm test:coverage        # o mesmo + cobertura (é o que o CI roda; threshold 90%)
pnpm typecheck            # tsc --noEmit
pnpm lint                 # eslint (lint:fix para corrigir; não existe script format)
pnpm test:integration     # tests/integration, postgres/redis via testcontainers (docker)
pnpm test:e2e             # tests/e2e, postgres + Firestore de dev (gcloud ADC) e guias (GUIAS_AUTH_TOKEN)
NODE_ENV=test pnpm vitest run src/modules/copilot   # só um módulo (o AGENTS.md pede para não rodar o vitest inteiro à toa: vaza memória)
```

Camadas e regras: `AGENTS.md` (só `src/**/*.spec.ts` conta para cobertura e roda no CI; integração e e2e são locais; e2e que cria algo em dev limpa no `afterAll` com prefixo `E2E-`).

## Rodar local

1. `docker compose up -d` sobe postgres (5432), emulador do Pub/Sub (8681) e redis (6379). Se as portas estiverem ocupadas, postgres e emulador podem subir em outras portas (ajustar `DATABASE_URL`/`PUBSUB_ENDPOINT`), mas o **Redis tem a porta 6379 fixa no código** fora de prd (`src/infra/redis/redis.plugin.ts`; em prd usa sentinel em 26379, `name: mymaster`): só dá para trocar o host (`REDIS_HOST`). Com a 6379 ocupada por outro projeto, parar o container dele ou aceitar dividir o Redis.
2. `pnpm db:migrate` (tabela `platform_actions` e afins).
3. `pnpm dev` (`tsx watch --env-file=.env ./src/index.ts`), porta `PORT` (3000). Health: `GET http://localhost:3000/healthz`.

Com `PUBSUB_ENDPOINT` definido e `NODE_ENV` diferente de `production`, todos os tópicos e subscriptions são criados vazios no emulador; o Firestore e os serviços HTTP continuam sendo os de **dev** de verdade (leitura e escrita). Nunca rodar local sem o emulador: o processo entraria nas subscriptions do pod de dev.

## Simular uma mensagem de cliente (emulador)

O emulador aceita a API REST do Pub/Sub. Os nomes completos dos tópicos usam o projeto de dev (`src/infra/google-cloud/pubsub/topics.ts`).

```bash
pub() { # $1 = projects/<p>/topics/<t>, $2 = json, $3 = atributos json (opcional)
  curl -s -X POST "http://localhost:8681/v1/$1:publish" -H 'Content-Type: application/json' \
    -d "{\"messages\":[{\"data\":\"$(printf '%s' "$2" | base64 -w0)\",\"attributes\":${3:-{\}}}]}"
}
# evento de ticket (cria a sessão do agente se o grupo estiver mapeado; Concierge dev = 29041744154012)
pub projects/contabilizei-crm-dev/topics/zendesk-webhooks-tickets '{"ticket":{"id":12345,"status":"open","via":"WhatsApp","group_id":"29041744154012","sunshineConversationId":"conv-teste","assignee_email":"voce@contabilizei.com.br","tags":[]}}'
# mensagem do cliente (orquestração + dicionário do copilot)
pub projects/contabilizei-crm-dev/topics/zendesk-webhooks-conversations '{"events":[{"payload":{"conversation":{"id":"conv-teste"},"message":{"id":"m1","author":{"type":"user"},"content":{"type":"text","text":"preciso emitir uma nota"}}}}]}'
```

O ticket precisa existir nas coleções da AIDA de dev (`zendesk_ticket`/`zendesk_controle_ticket` em `aida-stg`/`aida-jarvis`) para os fluxos que buscam o ticket por id ou conversa; o caminho mais confiável é usar um ticket real do Zendesk de dev (WhatsApp de teste). A resposta do agente sai pelos tópicos `atendimento-zendesk-*` do emulador, onde ninguém consome: dá para inspecioná-los criando uma subscription no emulador.

## Disparar as copilot actions

- **Gatilho classificação (emulador)**: `pub projects/aida-stg/topics/aida-classifier-classification-event '{"ticket_id":"12345","conversation_id":"conv-teste","question":"emite uma nota de 1000 para a empresa X","category":"NOTA FISCAL"}' '{"category":"NOTA FISCAL"}'` (o filtro é pelo **atributo** `category`).
- **Gatilho manual** (local ou dev pelo Bruno `docs/bruno/copilot/create-actions-session.bru`): `POST /copilot/actions/session` `{"ticketId":"12345","conversationId":"conv-teste","assigneeEmail":"voce@contabilizei.com.br","message":""}`. 422 = ticket sem CNPJ ou sem responsável.
- **Executar/recusar/manual/lote**: `POST /copilot/actions`, exemplos e cuidados em [[copilot-actions#Como testar cada ação]].
- **Retorno da NF (emulador)**: `pub projects/contabilizei-experts-dev/topics/experts-nfs.bcast.nfs.result '<ConciergeAcknowledgeNfDTO>' '{"origem":"COPILOT_ACTIONS"}'`.
- Pré-condições reais: responsável com `actions=true` na `ai_flag` (Firestore `aida-stg`, banco `aida-jarvis`; cache de 2 h no Redis `ai_flag_<email>`), ticket aberto com CNPJ, e o canais-adk de dev respondendo o `copilot_actions_agent`.

## Em dev (sem rodar local)

- Bruno: `docs/bruno`, ambiente `dev` (`https://api-dev.contabilizei.com.br/zendesk-agents`, header `x-ctbz-api-gateway-token` com `kong_token_bruno_dev` no `.env` da coleção). Coleção geral também em `~/repositories/experts-bruno`.
- Logs: Cloud Logging do projeto `contabilizei-dev-01` (workload `zendesk-agents`, namespace `crm-dev`), filtrar por `jsonPayload.ticketId`; o serviço loga `ticketId` em toda linha.
- Dados: documento `copilot_actions` do ticket no Firestore `contabilizei-crm-dev` `(default)`.
