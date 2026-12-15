---
name: armadilhas-zendesk-agents
description: "Armadilhas do zendesk-agents e do copilot actions: clone antigo, token do registry privado sem gravar no ~/.npmrc, emulador obrigatório para rodar local sem roubar mensagens de dev, Bruno desatualizado, sub de classificação fora do terraform, campo tll, flag actions na ai_flag, dicionário que dispara com fala do atendente"
metadata:
  type: reference
tags:
  - zendesk-agents
  - copilot
  - armadilhas
repositorio: zendesk-agents
---

# Armadilhas do zendesk-agents

Levantadas em 2026-12-14 (`master` @ `6322301`). Ver [[visao-geral-zendesk-agents]], [[copilot-actions]] e [[rodar-e-testar-zendesk-agents]].

## Repositório e ambiente local

- **Dois clones**: o atual é `~/repositories/ctbz_experts_atendimento-canais_zendesk-agents` (GitLab `ctbz/experts/atendimento-canais/zendesk-agents`). O `~/repositories/zendesk-agents` aponta para o projeto antigo `ctbz/atendimento/geral/zendesk-agents` e parou em 2026-09-02; o levantamento automático de [[dependencias-zendesk-agents]] (2026-11-19, `f4a9563`) foi gerado sobre ele.
- **`pnpm install` dá 401/403 no `@contabilizei-private`**: o `.npmrc` do repo não tem token. Use o npmrc temporário com token do `gcloud` (receita em [[rodar-e-testar-zendesk-agents]]); **não** use `--credential-config ~/.npmrc` nem o alias `gcloud-private`: o `~/.npmrc` é symlink do `~/dotfiles/.config/.npmrc` e o token iria parar no repositório versionado. Uma linha `_authToken` vencida no `~/.npmrc` também dá 403 em pacotes aleatórios (`event-workers`, `telemetry`), mesmo com `curl` respondendo 200.
- **`isLocal()` é `NODE_ENV !== 'production'`**: rodando local, o cliente Pub/Sub liga `emulatorMode` e usa `PUBSUB_ENDPOINT` (`src/infra/google-cloud/pubsub/pubsub.client.ts`). Com o emulador, tópicos e subscriptions são criados vazios nele. Sem `PUBSUB_ENDPOINT`, o comportamento não é o de dev real; e com credencial real sem emulador, o processo local entraria nas mesmas subscriptions do pod de dev e **roubaria mensagens** do ambiente compartilhado.
- **Firestore e serviços HTTP não têm emulador**: localmente o serviço lê e grava no Firestore de dev de verdade (CRM `contabilizei-crm-dev`, AIDA `aida-stg`) via ADC, e chama canais-adk/experts-nfs de dev.
- **Ambiente vem do `GCLOUD_PROJECT`**: só `contabilizei-crm` liga a config de prd; qualquer outro valor (inclusive vazio) usa a de dev.
- **Portas fixas** no `docker-compose.yml`: 5432 (postgres), 8681/8682 (pubsub), 6379 (redis), e o serviço em 3000. Se outro projeto já ocupa (em 2026-12-14 o `microsservico-agrupamento-guias` usava 3000 e 6379), subir o compose falha. `PORT`, `DATABASE_URL` e `PUBSUB_ENDPOINT` aceitam outra porta, mas o Redis fora de prd é sempre `REDIS_HOST:6379` (`src/infra/redis/redis.plugin.ts`); em prd é sentinel `26379`/`mymaster`.
- **Spec de integração desatualizado**: `tests/integration/copilot-actions-trigger.spec.ts` falha em 3 casos (espera fallback de 60 s, o código agenda pelo debounce de 12 s); a integração não roda no CI.
- **Clone parcial** (`[blob:none]`): `git log -S`/`-G` baixa blobs sob demanda e leva minutos; preferir `git log -- <caminho>`.
- O `AGENTS.md` pede 100% de cobertura e `npm run format`; o threshold real é 90% (`vitest.config.ts`) e o script `format` não existe (usar `pnpm lint:fix`).

## Copilot actions

- **A flag que liga o copilot de ações é `actions` na `ai_flag` do Firestore da AIDA** (`aida-jarvis`), cacheada 2 h no Redis (`ai_flag_<email>`). Liberar um assessor e testar na hora pode falhar pelo cache. A `copilot_flags` do CRM (2026-12-14) ainda não é lida pelas ações, só pelo consultor.
- A flag é conferida duas vezes: do **responsável** do ticket na criação da sessão e do **usuário que executa** na pré-execução. Executar com um e-mail sem flag dá 500 "user does not have copilot actions flag enabled".
- **Ticket sem CNPJ ou sem responsável**: gatilho automático só loga e desiste; o manual devolve 422. Uma sessão sem CNPJ não sugere nem executa nada.
- **O dicionário dispara também com mensagem do atendente** (`authorType` `business`), e termos genéricos como "fazer", "enviar", "receber", "solicitar" estão na lista (`COPILOT_ACTIONS_DICTIONARY`). Muitas sessões nascem por isso.
- **A subscription da classificação (`zendesk-agents.sub.v1.copilot-actions`) não está no terraform**: é criada pelo código no projeto do `GCLOUD_PROJECT`, com o filtro de categoria. Mudar `categories` no config **não altera** o filtro de uma subscription já criada (o filtro do Pub/Sub é imutável).
- **O documento expira pelo campo `tll`** (9 meses), não `ttl`; a política de TTL do Firestore precisa apontar para esse nome. O knowledge book fala em `ttl`.
- **Sessão vive 24 h no Redis**, mas `session_id` fica no documento por meses; o app decide se mostra "Verificar Sessão" por `session_expires_at`. Ticket resolvido vence o prazo na hora (pode reabrir).
- **`emitir_nota` fica `EXECUTING` até o callback do experts-nfs**; se a subscription `concierge-acknowledge-nf` parar, as ações ficam penduradas. O mesmo para `cancelar_nota` em análise (desfecho chega uma vez só; por isso exactly-once e retenção de 7 dias).
- **`ERRO_ENVIO` pode ter chegado à prefeitura**: o comentário avisa para conferir antes de tentar de novo (a trava de duplicidade do experts-nfs dura 1 h).
- **O emissor é sempre o CNPJ da sessão** (`state.user_cnpj`), não o que vem nos args do front.
- **Tudo em `args` vai para o log** do `ActionsExecutionHook` (tomador, valores).
- **Um hook que falha no construtor derruba todas as ações** (`ActionsExecutionHook.getHooks` monta o mapa inteiro de uma vez).

## Bruno (`docs/bruno`)

- `copilot/actions-execute.bru` não tem o campo `action`, obrigatório no `ActionsDTO`: a chamada é recusada na validação.
- `copilot/warnings/create-warning.bru` chama `POST /copilot/warnings`, rota que não existe (só `GET` e `PATCH /:id/close`).
- Não há `.bru` para `pdf_nota`, `recalcular_guia`, `recorrencia_nota`, rotas `recalculo-guia/*`, consultor (exceto `consultor-messages`), `admin/copilot-flags` nem `admin/platform-actions`.
- O ambiente usa `token_kong` em `x-ctbz-api-gateway-token` (header de coleção), com `{{process.env.kong_token_bruno_dev}}`; não segue o padrão `gcp_token`/`jwt_token` das instruções comuns.
