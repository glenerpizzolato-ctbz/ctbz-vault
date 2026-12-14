---
name: rodar-e-testar-canais-adk
description: "Como instalar, rodar localmente e testar o canais-adk: pré-requisitos (pnpm 11, token do registry privado, ADC no aida-stg, Postgres, ripgrep), .env mínimo apontando para dev, dev UI, chamadas HTTP de exemplo, como testar cada fluxo (Concierge, NF, cancelamento, recálculo, CD, copilot), evals, e o resultado real de typecheck, lint, testes unitários, integração e um turno local em 2026-12-14"
metadata:
  type: reference
tags:
  - canais-adk
  - testes
  - rodar-local
  - concierge
  - copilot
repositorio: canais-adk
retrato: "master 75b6601 (2026-12-09), executado em 2026-12-14"
---

# Rodar e testar o canais-adk

Contexto do serviço em [[visao-geral-canais-adk]] e [[agentes-canais-adk]]; cuidados em [[armadilhas-canais-adk]].

## Resultado do que foi executado em 2026-12-14 (master 75b6601)

| Comando | Resultado |
|---|---|
| `pnpm install --frozen-lockfile` | Falhou com 401 no `@contabilizei-private/*` até gerar o token do Artifact Registry; depois passou em 13s |
| `pnpm run typecheck` (`tsc --noEmit`, TypeScript 7) | Passou, ~4s |
| `pnpm run lint:check` (`biome check .`) | Falhou localmente só por formatação de `.opencode/package.json` e `.vscode/settings.json`, que são arquivos locais ignorados pelo git; `pnpm exec biome check src` passa com 2 avisos (imports sem uso em `agents.spec.ts:395` e `prompts/nota-fiscal/devolutiva.spec.ts:1`). No CI o checkout não tem esses arquivos |
| `pnpm exec vitest run --no-coverage` (o `pnpm test`) | Passou: 203 arquivos, 4.406 testes, 2 skipped, ~40s |
| `pnpm run test:coverage` (o que o CI roda, limiar de 90% em linhas, funções, statements e branches) | 1 falha por timeout de 5s em `src/application/hooks/notafiscal/conducao-resumo.spec.ts` ("runs the trilha-indisponível step…"), que passa sozinho (2 de 3 execuções isoladas): teste instável sob carga, com `await import` dentro do teste |
| `pnpm run test:integration` (testcontainers, precisa de Docker) | 16 de 18 passaram. Falharam `cenarios-limite.spec.ts` ("[NF_EM_ANALISE]…": o prompt não tem mais o texto `invente prazo`) e `emitir-marcador.spec.ts` ("porta direta com flag ligada": o `emitir` saiu com `devolutiva`). A suíte não é gate de CI e está defasada do código |
| Servidor local (`tsx` com `.env` próprio, Postgres em Docker, `PORT=3001`) | Subiu em ~10s; `/healthz` 200, `/dev/agents` lista os 9 agentes, criar/ler/apagar sessão OK; turno do `knowledge_book_agent` respondeu em 14,5s; turno do `concierge_experts` deu **500 `Invalid URL`** sem `ZENDESK_AGENTS_URL` e respondeu a saudação (envelope `MESSAGE`) em ~6s com `PLATFORM_ACTIONS_DISABLED=true` |

Não executados (custam modelo, mexem em dado de dev ou pedem segredo): `pnpm test:e2e`, os evals com `RUN_SKILL_EVAL=1`, turnos de NF, cancelamento, recálculo, CD e copilot ponta a ponta.

## Pré-requisitos

1. **Node e pnpm**: a imagem usa `node:24-alpine`; Node 22.19 funcionou local. pnpm 11.10.0 (`packageManager`).
2. **Registry privado**: npmrc temporário com token do `gcloud` (receita em [[rodar-e-testar-zendesk-agents]]); **não** use `--credential-config ~/.npmrc` nem o alias `gcloud-private`: o `~/.npmrc` é symlink do `~/dotfiles/.config/.npmrc` e o token iria parar no repositório versionado. O token dura cerca de 1h:
   ```bash
   umask 077; TMP=$(mktemp)
   { grep -v _authToken ~/.npmrc; echo "//us-central1-npm.pkg.dev/contabilizei-tools-production/npm/:_authToken=$(gcloud auth print-access-token)"; } > "$TMP"
   npm_config_userconfig="$TMP" pnpm install --frozen-lockfile; rm -f "$TMP"
   ```
3. **ADC**: `gcloud auth application-default login`. Com o usuário do time ele chama o Vertex no `aida-stg`, lê os buckets do knowledge book de stg, lê o Firestore e publica métricas no Pub/Sub do `aida-stg`, e consegue ID token para os Cloud Run de dev (testado: `GET /v3/empresa/12996446000105/elegibilidade` no experts-nfs de dev deu 200).
4. **Postgres**: `docker compose up -d database` (porta 5432, senha `postgres`) ou qualquer Postgres local. O app cria as tabelas do ADK sozinho no boot. Não há VPN envolvida: o serviço não usa os clusters privados.
5. **ripgrep em `/usr/bin/rg`** para a tool `kb-search-content` (ou `KNOWLEDGE_BOOK_RG_PATH`); sem ele a busca de conteúdo no knowledge book falha (as outras duas tools funcionam).
6. **Porta**: o `.env.example` sugere `PORT=3000`, mas o zendesk-agents local também usa 3000; a coleção Bruno usa `http://localhost:3001` para o canais-adk.

## .env mínimo apontando para dev

Não existe `.env` versionado; o `pnpm dev` exige um (`--env-file=.env`). Atenção: o README do e2e avisa que o `.env` que circula no time costuma apontar para **produção**; confira as URLs antes de rodar. Mínimo que sobe o servidor e roda Concierge e knowledge book (valores de dev tirados de `canais-adk.dev.yml` do repositório `pipeline`):

```bash
PORT=3001
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/postgres
GOOGLE_CLOUD_PROJECT=aida-stg
GOOGLE_GENAI_USE_VERTEXAI=TRUE        # não está no .env.example; sem ele o @google/genai não usa a Vertex
GOOGLE_CLOUD_LOCATION=global          # idem
GCLOUD_CRM_PROJECT_ID=contabilizei-crm-dev   # nunca contabilizei-crm: é onde saem os comandos de ticket
KNOWLEDGE_BOOK_BUCKET=ctbz-aida-knowledge-book-stg
KNOWLEDGE_BOOK_PROCESSOS_BUCKET=ctbz-aida-knowledge-book-processos-stg
ARTIFACTS_GCS_BUCKET=contabilizei-agents-artifacts-dev
EXPERTS_NFS_URL=https://experts-nfs-416872398669.us-central1.run.app
BOTS_API_URL=https://api-dev.contabilizei.com.br/bots-api
BOTS_API_KEY=<chave do consumer de dev do bots-api>
PLATFORM_ACTIONS_DISABLED=true        # ou ZENDESK_AGENTS_URL/ZENDESK_AGENTS_API_KEY válidos
```

Para os outros fluxos, somar (valores de dev no `pipeline`; segredos no Secret Manager `atendimento-canais-dev_*` ou com o dono do consumer no Kong): `AIDA_BACK_URL=http://api-gateway.ctbz.dev/aida-back` + `AIDA_BACK_TOKEN` (funções aida), `ZENDESK_AGENTS_URL` + `ZENDESK_AGENTS_API_KEY` (recálculo; localmente pode ser o zendesk-agents rodando em `http://localhost:3000`, sem Kong, e aí a chave não é validada), `CERTIFICADO_DIGITAL_URL` + `CERTIFICADO_DIGITAL_AUDIENCE` + `CERTIFICADO_DIGITAL_SSO_SECRET` (CD), `EXPERTS_SERVICE_BASE_URL` + `EXPERTS_SERVICE_API_KEY` e `MS_NPS_BASE_URL` + `MS_NPS_API_KEY` (customer summary, feedback), `ATEND_ZENDESK_URL` + `ATEND_ZENDESK_API_KEY` (tempo médio de resolução), `AGENT_EVAL_URL` (envio automático), e as flags `CANCEL_NF_ENABLED`, `CANCEL_NF_ALLOWLIST_CNPJ`, `CD_SKILL_ENABLED`, `CD_SKILL_FASE`, `CD_SKILL_ALLOWLIST_CNPJ`, `NF_DEVOLUTIVA_SESSAO_ENABLED`.

Os ids de grupo do Zendesk (`ZENDESK_*_GROUP_ID`) só importam para as tools de transferência dos agentes de NF/massivo; com a sessão sem `user_ticket_id` nada é publicado.

## Comandos

```bash
pnpm install --frozen-lockfile
pnpm dev                         # tsx watch com .env (dev UI em http://localhost:$PORT/)
pnpm test                        # vitest unitário (src/**/*.spec.ts), sem cobertura
pnpm run test:coverage           # o do CI, com limiar de 90%
pnpm run typecheck               # tsc --noEmit
pnpm run lint:check              # biome check . (lint:fix e format corrigem)
pnpm run test:integration        # tests/integration, Postgres em testcontainers, modelo roteirizado (precisa de Docker)
pnpm run test:e2e                # tests/e2e, Vertex e experts-nfs de dev de verdade (ver tests/e2e/README.md)
pnpm run proxy                   # gcloud run services proxy canais-adk-dev na porta 3000: fala com o canais-adk de DEV com a sua identidade
pnpm run build && pnpm start     # build com esbuild (build.ts) e start com OTel
```

O lefthook roda biome no pre-commit e `vitest run --coverage` no pre-push.

## Conversar com um agente localmente

**Dev UI** (só fora de produção): abrir `http://localhost:3001/`, escolher o agente, informar o `userId` (o CNPJ), ajustar o JSON de state (o padrão traz `user_cnpj`, `user_telefone`, `user_plano`, `user_ticket_id`, `data_atual`, `empresa`) e conversar; ela usa `POST /v2/agents/:agent/stream` e lista as sessões do agente e usuário. O id de sessão é `dev-…`.

**HTTP**: a sessão precisa existir antes do turno.

```bash
B=http://localhost:3001; CNPJ=12996446000105; S=teste-$(date +%s)
curl -X POST $B/apps/concierge_experts/users/$CNPJ/sessions/$S -H 'content-type: application/json' \
  -d '{"user_cnpj":"'$CNPJ'","data_atual":"14/12/2026","user_plano":"expert_essencial"}'
curl -X POST $B/v2/agents/concierge_experts -F user_id=$CNPJ -F session_id=$S -F 'text=Oi, bom dia'
curl -X POST $B/v2/agents/concierge_experts -F user_id=$CNPJ -F session_id=$S -F 'text=segue a nota' -F files=@nota.pdf
curl -X DELETE $B/apps/concierge_experts/users/$CNPJ/sessions/$S
```

Para imitar o zendesk-agents, use `session_id` no formato `<conversationId>-<ticketId>` e o state descrito em [[visao-geral-canais-adk]]. **Não ponha `user_ticket_id` real**: com ele, transferências e tags das tools viram mensagens no tópico `atendimento-zendesk-atualizar-ticket` do `GCLOUD_CRM_PROJECT_ID` e mexem no ticket.

**Coleção Bruno**: `docs/bruno` tem pastas `sessions`, `copilot`, `copilot_actions`, `notafiscal_nacional`, `notafiscal_exterior`, `notafiscal_massivo` e `healthcheck` (`/healthz`), com ambientes `local` (`http://localhost:3001`), `dev` e `prd`. Não há pasta do `concierge_experts`, e os ambientes `dev`/`prd` apontam para `api(-dev).contabilizei.com.br/contabilizei-agents` (o serviço legado), não para o canais-adk (ver [[armadilhas-canais-adk]]). O `~/repositories/experts-bruno` não tem coleção do canais-adk. O body de exemplo da sessão do copilot (`docs/bruno/copilot/create session.bru`) é bom ponto de partida para o state.

**Contra dev, sem subir nada**: `pnpm run proxy` abre o `canais-adk-dev` em `localhost:3000` com a sua identidade (precisa de `run.invoker`); as mesmas chamadas HTTP funcionam. Para conversar com o Concierge de dev com state real, o atendimento-canais-admin cria sessões de teste pelo proxy do zendesk-agents (`/proxy/canais-adk/sessions`, ids começando com `T`).

## Testar cada fluxo

- **Concierge (triagem, skills, transferência)**: sessão em `concierge_experts`, mensagens livres. Com `BOTS_API_KEY` válida o `concierge_empresa` vem preenchido; sem ela o prompt fica sem CNPJ e transfere com `API_FAILURE` quando precisa de função de negócio. A saída é o array de envelopes; transferência aparece como `ACTION TICKET_UPDATE`.
- **Emitir NF**: pelo Concierge ("quero emitir uma nota") ou direto em `notas_fiscais_v3_nacional`/`_exterior`. Precisa de `EXPERTS_NFS_URL` de dev (ID token do ADC funciona). Cuidado: a tool `emitir` enfileira emissão de verdade no experts-nfs do ambiente apontado; pare antes da confirmação final se não quiser emitir. O `emitir` só sai depois do resumo e do "sim" do cliente.
- **Cancelar NF**: `CANCEL_NF_ENABLED=true` e o CNPJ em `CANCEL_NF_ALLOWLIST_CNPJ` (ou `CANCEL_NF_ROLLOUT_PCT=100`); fora disso as tools devolvem `CANCELAMENTO_INDISPONIVEL` e o agente transfere. `cancelamento-solicitar` cancela de verdade (só nota do mês atual).
- **Recálculo de guia**: sem `PLATFORM_ACTIONS_DISABLED` e com `ZENDESK_AGENTS_URL`/`ZENDESK_AGENTS_API_KEY` (zendesk-agents local ou dev via Kong com o consumer `canais-adk-to-zendesk-agents`). `impostos_solicitar_recalculo_guia` enfileira recálculo real no contabilizei-guias do ambiente; as outras quatro tools só leem.
- **Certificado digital**: `CD_SKILL_ENABLED=true`, `CD_SKILL_FASE` (2 é o de dev/prd), CNPJ em `CD_SKILL_ALLOWLIST_CNPJ` (ou a flag `allow_concierge_experts_cd` da empresa no bots-api de dev) e empresa Experts no `concierge_empresa` (precisa da `BOTS_API_KEY`), mais as variáveis `CERTIFICADO_DIGITAL_*`. Conferir no state `cd_roteavel = 'true'`. Os goldens do CD estão em `certificado-digital/golden-set-*.spec.ts`.
- **Copilot**: sessão em `copilot` com o state do Bruno (`user_cnpj`, `user_plano`, `user_ticket_id`, `user_conversation_id`, `data_atual`…) e `POST /v2/agents/copilot`; a saudação depende do ticket no Firestore `aida-jarvis`. Envio automático: `POST /apps/copilot/users/<cnpj>/sessions/<id>/automatic-sending-eval` com `AGENT_EVAL_URL` (o runtime precisa de `run.invoker` no agent-eval).
- **Devolutiva da NF**: `NF_DEVOLUTIVA_SESSAO_ENABLED=true` e `sessao_aguarda_devolutiva: true` no state; o zendesk-agents usaria `PUT .../nf-devolutiva/arquivo`. Há e2e opt-in (`E2E_DEVOLUTIVA=true`).
- **Massivo**: suíte e2e própria (`tests/e2e/README.md`): `docker compose up -d database`, `cp tests/e2e/.env.e2e.example tests/e2e/.env.e2e`, `pnpm test:e2e`; a emissão só roda com `E2E_ALLOW_EMISSION=true` e a suíte aborta se `EXPERTS_NFS_URL` for de produção.

## Evals (custam chamadas de modelo)

Roteamento das skills do Concierge (e do copilot, `copilot/skills/routing.eval.spec.ts`):

```bash
set -a && . ./.env && set +a
RUN_SKILL_EVAL=1 npx vitest run --no-coverage src/application/agents/concierge-experts/skills/routing.eval.spec.ts
```

Variáveis: `SKILL_EVAL_MODEL`, `SKILL_EVAL_THINKING` (ex. `HIGH`), `SKILL_EVAL_MIN_ACCURACY` (piso 0.85). Último número registrado em `docs/concierge-experts.md`: 91,5% (483/528, 3 rodadas). A parte determinística (corpus íntegro, mínimo de 8 casos por skill) roda sempre no `pnpm test`.

## Massa de teste

O repositório não traz uma lista "oficial" de CNPJs de teste. Os que aparecem no código e na config de dev: `12996446000105` (allowlist do `ff_knowledge_base_enabled` em `src/domain/feature-flags/feature-flags.service.ts`, presente nas allowlists de CD e de cancelamento de dev, elegível no experts-nfs de dev) e `19747018000180` (body de exemplo do Bruno do copilot, na allowlist de CD de dev). As listas completas estão em `CD_SKILL_ALLOWLIST_CNPJ` e `CANCEL_NF_ALLOWLIST_CNPJ` de `canais-adk.dev.yml` no repositório `pipeline`.

## Aviso de procuração a vencer (PRD-179479), testado em 2026-12-14

- **Flag**: `PROCURACAO_AVISO_ENABLED=true` (opt-in). Em 2026-12-14 ela não estava no `canais-adk.dev.yml` do `pipeline` (MR !3928 no `ctbz/devops/recursos/pipeline`). O usuário do time **não consegue** ligar env direto no Cloud Run `canais-adk-dev` (`gcloud run services update` falha com `artifactregistry.repositories.downloadArtifacts` no AR `contabilizei-tools-production`): ou vai pelo pipeline, ou testa local.
- **Massa no experts-nfs de dev** (`GET /v3/empresa/<cnpj>/elegibilidade`, campos `possuiProcuracaoEcac`/`validadeProcuracaoEcac`): `46724740000171` vence 31/12/2026 (na janela), `19747018000180` vencida 31/12/2025, `69296550000104` vence 2030 (fora), `12996446000105` sem data. Para mudar a data em dev, limpar o cache com `DELETE /v3/empresa/<cnpj>/elegibilidade`.
- **Teste local contra dev**: `.env` da seção acima + `PROCURACAO_AVISO_ENABLED=true`; a `BOTS_API_KEY` de dev está no segredo `secret-e803067d-3bae-458b-bb85-0caf1c704b37` do `atendimento-canais-dev` (o usuário do time não tem `secretAccessor`; pedir ao dev que tem). Na worktree do BahCode o `PORT` do ambiente (ex: 3670) vence o do `.env` (`node --env-file` não sobrescreve variável já exportada). O `pkill` do `tsx watch` deixa o `node` filho órfão na porta.
- **Armadilha**: o prefetch tem timeout de 1,5 s; com ~10 sessões em paralelo o experts-nfs de dev estourou e o lookup virou `erro` (o atendimento segue normal).
- **Testar direto no `canais-adk-dev` sem proxy**: o `pnpm run proxy` precisa do componente `cloud-run-proxy` do gcloud (instalação com sudo). Alternativa: chamar `https://canais-adk-dev-vl3ajw2yiq-uc.a.run.app` com `X-Serverless-Authorization: Bearer $(gcloud auth print-identity-token)` (ingress `all`). Não use `/healthz` para checar: o front do Google reserva a rota e devolve 404 HTML; o 404 JSON da aplicação (`Route GET:... not found`) já prova que chegou. Logs: `jsonPayload.message` no Cloud Logging do `atendimento-canais-dev`.
- **Flag nova do pipeline só entra com pipeline nova**: depois do merge no `pipeline`, o retry do job `cloudrun-deploy-dev` reaproveita o `$CLOUDRUN_DEPLOY_COMMAND` da pipeline antiga (sem a variável). É preciso criar pipeline nova do MR (`POST projects/:id/merge_requests/<iid>/pipelines`) e dar play no `cloudrun-deploy-dev` (manual).
- **ID de sessão nos testes**: use o formato de teste do proxy, `T<hex>-T<n>` (ex: `T$(openssl rand -hex 8)-T$(date +%s%3N)`). As tools de impostos do zendesk-agents validam `session_id` com `/^T?[0-9a-f]+-T?\d+$/`. Com outro formato (ex: `e2e-…`), o agente fica chamando `impostos_listar_guias` em loop até estourar o tempo, e a rota do ativo de guias cai em "sem guias".
- **Simular o que o zendesk-agents injeta**: transferência pendente = mandar como texto `SYSTEM_MESSAGE: [TRANSFERENCIA_PENDENTE] O cliente pediu atendimento humano e não respondeu à pergunta sobre o assunto. Transfira agora para o assessor, com o resumo da conversa.` (texto em `pending-transfer.ts` do zendesk-agents). Retorno do ativo de guias = criar a sessão com `concierge_template_ativo: "experts_empacotamento_guias_impostosb"` (ou `exp_guias_diag_*`). Em dev, a rota não acha as guias do pacote (aida-back `impostos_empresa` vem vazio) e transfere com `ia_retorno_ativo_guias_sem_guias`.
- **Massa com guia vencida em dev**: `31921084000120` (INSS 12/2022, 13º 12/2023 e parcelamento em atraso; procuração vence 31/12/2026).
- **Segunda tentativa da procuração** (commit `7e17773`): a elegibilidade do experts-nfs de dev leva de 0,3 s a 2 s, conforme o cache. Para forçar o timeout e ver a retentativa, rode `DELETE /v3/empresa/<cnpj>/elegibilidade` antes da sessão; no log aparecem `procuracao prefetch failed` com `tentativa=1` e, no turno seguinte, `procuracao_lookup` de novo.
- Roteiro T1–T17 e resultados no comentário do PRD-182727 (anexo `evidencias-PRD-182727-2026-12-14.md`).
