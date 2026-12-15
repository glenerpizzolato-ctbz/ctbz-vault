---
name: armadilhas-canais-adk
description: "Armadilhas e particularidades do canais-adk (variáveis de ambiente com nome divergente, Concierge que quebra sem ZENDESK_AGENTS_URL, globalInstruction do raiz valendo para os subagentes, comandos de ticket por Pub/Sub, Bruno apontando para o serviço legado e com token literal, suítes locais defasadas) e as divergências entre o knowledge book do time, a proposta do PRD-179479 e o código"
metadata:
  type: reference
tags:
  - canais-adk
  - armadilhas
  - concierge
repositorio: canais-adk
retrato: "master 75b6601 (2026-12-09), conferido em 2026-12-14"
---

# Armadilhas do canais-adk

Contexto em [[visao-geral-canais-adk]]; como rodar em [[rodar-e-testar-canais-adk]].

## Rodando local

- **Concierge quebra inteiro sem `ZENDESK_AGENTS_URL`.** O MCP `platform-actions` entra no toolset de todo turno; sem a URL o ADK lança `TypeError: Invalid URL` ao abrir a sessão MCP e o turno volta 500. Local: `PLATFORM_ACTIONS_DISABLED=true` ou apontar para o zendesk-agents (local na porta 3000 ou dev via Kong). Confirmado rodando em 2026-12-14.
- **`.env.example` não tem `GOOGLE_GENAI_USE_VERTEXAI=TRUE` nem `GOOGLE_CLOUD_LOCATION=global`**, que o deploy define; sem eles o `@google/genai` não vai para a Vertex.
- **O `.env` que circula no time costuma apontar para produção** (aviso do `tests/e2e/README.md`). Conferir `EXPERTS_NFS_URL`, `GCLOUD_CRM_PROJECT_ID` e `DATABASE_URL` antes de rodar.
- **Sessão com `user_ticket_id` mexe em ticket de verdade.** As tools `transfer_to_human`, `close_current_ticket`, `aplicar_tags_cd`, `aplicar_tags_cancelamento` e os eventos do retorno de guias publicam em `projects/$GCLOUD_CRM_PROJECT_ID/topics/atendimento-zendesk-atualizar-ticket`. Teste local sem ticket real e com `contabilizei-crm-dev`.
- **Métricas locais caem no BigQuery de stg**: `Metric` publica em `contabilizei-agents.bcast.metrics` do `GOOGLE_CLOUD_PROJECT` (com `aida-stg`, vai para a tabela de stg).
- **`kb-search-content` usa o binário `/usr/bin/rg`** (`src/domain/knowledge-book/search-content.tool.ts:18`); máquina sem ripgrep precisa instalar ou definir `KNOWLEDGE_BOOK_RG_PATH`.
- **Porta 3000** é a do `.env.example` e também a do zendesk-agents local e do `pnpm run proxy`; o Bruno local usa 3001.
- **`pnpm install` dá 401** no `@contabilizei-private/*` sem o token do Artifact Registry: npmrc temporário com token do `gcloud` (receita em [[rodar-e-testar-zendesk-agents]]); **não** use `--credential-config ~/.npmrc` nem o alias `gcloud-private`: o `~/.npmrc` é symlink do `~/dotfiles/.config/.npmrc` e o token iria parar no repositório versionado. O `pnpm-workspace.yaml` tem `minimumReleaseAge: 7200` (dependência pública com menos de 5 dias não instala), com exceção para os pacotes privados.
- **`biome check .` acusa arquivos locais ignorados** (`.opencode/package.json`, `.vscode/settings.json`); o CI não os tem. Para conferir o que importa: `pnpm exec biome check src`.
- **Teste instável**: `conducao-resumo.spec.ts` ("runs the trilha-indisponível step and the resumo step…") estoura o timeout de 5s sob carga (com cobertura); repetir antes de investigar.
- **Suíte de integração defasada**: em 2026-12-14, 2 de 18 testes de `tests/integration/nf-devolutiva` falham contra o código atual (texto do prompt e marcador do `emitir` na porta direta). Não é gate de CI.

## Configuração e deploy

- **Nome da chave do atendimento-zendesk diverge**: o código lê `ATEND_ZENDESK_API_KEY` (`src/infra/clients/atendimento-zendesk/atendimento-zendesk.client.ts:13`), o `.env.example` e a mensagem de erro dizem `API_KEY_ATEND_ZENDESK`, e o `canais-adk.dev.yml` do `pipeline` injeta o segredo como `ATEND_ZENDESK_KEY` (o de prd está certo). Em dev, o client deve lançar ao ser usado (tool de tempo médio de resolução); conferir nos logs de dev antes de corrigir. A mensagem de erro do bots-api também cita `API_KEY_BOTS_API`, mas a variável lida é `BOTS_API_KEY`.
- **`SET_ENV_VARS` substitui todas as variáveis** do Cloud Run no deploy: o kill switch aplicado na mão (`gcloud run services update canais-adk-prd --region us-central1 --project atendimento-canais-prd --update-env-vars PLATFORM_ACTIONS_DISABLED=true`) some no próximo deploy se não for também para o `canais-adk.prd.yml`.
- **Só o valor exato `'true'`** liga (ou desliga, no caso do `PLATFORM_ACTIONS_DISABLED`) uma flag; listas de CNPJ e hosts usam `;` porque o deploy separa variáveis por vírgula.
- **CD em prd só entra pela flag de empresa**: `CD_SKILL_ROLLOUT_PCT=0` e sem `CD_SKILL_ALLOWLIST_CNPJ`; liberar um cliente é `POST /shared/v2/flags-empresas/{cnpj}/allow_concierge_experts_cd` no bots-api, gravada **sem telefone** (flag com telefone é ignorada sem aviso).
- **Em prd, `ZENDESK_EXPERTS_ASSESSORES_HUBS_GROUP_ID` e `ZENDESK_EXPERTS_DEFAULT_TRANSFER_GROUP_ID` são o mesmo id** (`5318557219868`).
- **Consumer `canais-adk-to-relacionamento-service` existe no kong-config** (dev e prd), mas nenhum código do canais-adk chama o relacionamento-service: consumer sobrando, candidato a remoção.
- **Código morto**: `ExpertsNfsClient.emitirWhatsapp` (`POST /v1/emissor-whatsapp/emitir`) não tem chamador.
- **Subir o `@google/adk` exige ler `docs/upgrading-adk.md`**: `adk-schema-indexes.ts` (falha em silêncio em produção se o layout de módulos mudar), `turn-load-artifacts.tool.ts`, `model-experiment.callback.ts` e `fallback-llm.ts` dependem de internals.
- **Coluna nova de métrica** exige rodar a DDL de `migrations/bigquery/` antes do deploy: a subscription BigQuery descarta campo desconhecido sem erro.

## Comportamento dos agentes

- **A `globalInstruction` é a do agente raiz.** No Concierge, a `instruction.md` do raiz vale para os subagentes de NF, NF exterior e CD; a `globalInstruction` própria dos agentes de NF (`NO_BUTTONS_GLOBAL_INSTRUCTION`) só vale na porta direta, porque o ADK ignora a de quem não é raiz.
- **Grupo de transferência é lista fechada no zendesk-agents** (`ASSESSORIA_EXPERTS`, `FATURAMENTO_EXPERTS`); `OUVIDORIA`, que a skill de reclamação ainda pode emitir em três exceções, faz o turno inteiro voltar como violação e a transferência não acontece (detalhe em `docs/concierge-experts.md`, seção Transferência).
- **O state inicial só chega na criação da sessão**: `concierge_template_ativo` e `sessao_aguarda_devolutiva` não mudam depois; o prefetch do Concierge roda uma vez por sessão (guard `concierge_prefetch`), então dado da empresa alterado no meio da conversa não aparece.
- **Prompt nunca deve citar tool que o agente não tem**: por isso recálculo, CD e cancelamento usam marcadores trocados junto com a flag; quem tira uma tool tira o trecho junto.
- **Funções aida resolutivas são bloqueadas** (`tools-blocklist.ts`, 66): skill que manda chamar função bloqueada gera alucinação. `agendar_live_onboarding` não está no blocklist.
- **`emitir`, `cancelamento-solicitar`, `impostos_solicitar_recalculo_guia` e `massivo-process` gravam de verdade** no ambiente apontado; o `copilot_actions_nf_agent` tem `emitir` no toolset, mas o `beforeTool` bloqueia.
- **Turno superado é cancelado**: o zendesk-agents faz debounce e desconecta; o canais-adk responde 499 e não grava a resposta. O copilot tem deadline de 195s porque o aida-back desiste em 210s.

## Coleção Bruno

- Os ambientes `dev` e `prd` de `docs/bruno` apontam para `api(-dev).contabilizei.com.br/contabilizei-agents` (o serviço legado), não para o canais-adk, que não tem rota no Kong. Só o `local` (3001) serve sem ajuste; para dev, `pnpm run proxy`.
- **`docs/bruno/environments/prd - Copy.bru` está versionado com um token literal** (881 caracteres, provável ID token do Google) e `base_url` do `canais-adk-dev`. ID token expira em 1h, mas segredo no git fere o padrão da coleção (segredo só em `docs/bruno/.env`); vale remover o arquivo.

## Divergências: knowledge book do time e proposta x código

- **Ficha `fichas/ctbz_experts_atendimento-canais_canais-adk.md`** (knowledge book): cita um agente `aida`, que não existe (há o `AidaToolset` e o client do Firestore `aida-jarvis`); não cita `notas_fiscais_v3_*`, `notas_fiscais_massivo_v1`, `knowledge_book_agent` nem `copilot_consultor`; diz que as rotas HTTP são `GET /` e `GET /dev/agents`, que são só da dev UI (a API real é `/apps/...`, `/v2/agents/...`, `/admin/...`); e não sabe o destino dos eventos, que é o tópico `contabilizei-agents.bcast.metrics` com subscription para o BigQuery `ctbz_agents_metrics`.
- **`knowledge-base/canais-adk/feature-flags-e-rollout.md`**: a terceira condição do `cdRoteavel` é "CNPJ na allowlist ou no rollout"; o código aceita também a flag de empresa `allow_concierge_experts_cd` do bots-api (`liberadoPorFlag`), que é o único caminho em prd hoje.
- **`docs/concierge-experts.md` (no próprio repositório)**: a tabela Montagem lista só o subagente `concierge_experts_notafiscal`; o código monta também `concierge_experts_notafiscal_exterior` e, com `CD_SKILL_ENABLED`, `concierge_experts_certificado_digital`.
- **"Copilot actions fica no zendesk-agents"**: em parte. O agente LLM `copilot_actions_agent` (e o subagente `copilot_actions_nf_agent`) mora no canais-adk; o zendesk-agents faz a orquestração e chama o agente.
- **Proposta do PRD-179479** ([[proposta-procuracao-prd-179479]]): confirmada no código — `globalInstruction(conciergeGlobalInstruction(...))` vale para os subagentes NF, NF exterior e CD; o `before-agent` faz `Promise.allSettled` de empresa (bots-api), flags de CD (bots-api, só com `CD_SKILL_ENABLED`) e memória (Firestore); o subagente de NF lê `GET /v3/empresa/:cnpj/elegibilidade` do experts-nfs (`experts-nfs.client.ts:217`, `hooks/notafiscal/elegibilidade.ts`, que também calcula o aviso de CD); envelopes com `TICKET_UPDATE`/`reason` como `USER_UNSATISFIED`; flags em `src/domain/feature-flags/*.switch.ts`; dev UI em `src/presentation/dev-ui`; teste local com `pnpm dev` e o `.env`. Ressalvas: o `Metric.fromContext` publica no Pub/Sub, e é a subscription que grava em `ctbz_agents_metrics` (não é escrita direta no BigQuery); o `.env` não é versionado e o `pnpm dev` não sobe o Concierge sem `ZENDESK_AGENTS_URL` (ou o kill switch).
