---
name: rodar-e-testar-canais-certificado-digital
description: "canais-certificado-digital: instalar com pnpm 12 e token do Artifact Registry, rodar testes/typecheck/lint/arch (747 testes ok em 2026-12-14), subir local com .env, chamar as rotas pela coleção Bruno em api/ (assinatura HMAC no pre-request) e homologar pelo cenário da empresa de teste 12996446000105 com scripts/cenario.sh"
metadata:
  type: reference
tags:
  - canais-certificado-digital
  - testes
repositorio: canais-certificado-digital
criado_em: 2026-12-14
retrato: "master 948a1aa (2026-12-04)"
---

# canais-certificado-digital: rodar e testar

O que o serviço faz: [[visao-geral-canais-certificado-digital]].

## Instalar

O `.npmrc` do repo só tem a linha do registry `@contabilizei-private` (o `pino-logger` vem do Artifact Registry); o `packageManager` é `pnpm@12.16.1`. Mesmo truque dos outros repos (npmrc temporário fora do repo, apagado depois):

```bash
T=$(mktemp); chmod 600 $T
printf '%s\n' "@contabilizei-private:registry=https://us-central1-npm.pkg.dev/contabilizei-tools-production/npm/" \
  "//us-central1-npm.pkg.dev/contabilizei-tools-production/npm/:_authToken=$(gcloud auth print-access-token)" > $T
CI=true npm_config_userconfig=$T npx -y pnpm@12.16.1 install --frozen-lockfile; rm -f $T
```

O README sugere `npx google-artifactregistry-auth` como alternativa. Install levou ~10 s.

## Verificações (resultado real em 2026-12-14)

| Comando | Resultado |
| --- | --- |
| `pnpm test` (vitest, sem cobertura) | **52 arquivos, 747 testes passaram**, 7 s |
| `pnpm typecheck` | ok |
| `pnpm lint:check` (Biome) | ok, 138 arquivos |
| `pnpm arch:check` | ok (0 erros em estrutura e fronteiras) |
| `pnpm test:coverage` | não rodado (mínimo 80%) |

Rodar com `npx -y pnpm@12.16.1 run <script>` se o pnpm global for outro. `coverage/` e `node_modules/` são gitignored.

## Subir local

`cp .env.example .env` e preencher `MONOLITO_AUTH_TOKEN`, `SSO_APP_SECRET` e `SSO_CLIENTES` (ex: `{"local":"qualquer"}` para você assinar as chamadas); trocar as URLs para dev (comentadas no `.env.example`: monolito `contabilizeiapp-dev-02.appspot.com/rest`, certificados HOM, `WEBVIEW_BASE_URL=https://webview-dev.ctbz.com.br/webviews/`, `GOOGLE_CLOUD_PROJECT=aida-stg`) e acrescentar `GCLOUD_PROJECT=atendimento-canais-dev`. Depois `pnpm dev` (tsx watch, porta 8080). Firestore e Pub/Sub usam o ADC do seu gcloud. ⚠️ Pendência do README: a credencial SSO usada hoje é a do `aida-back` de produção, e o HOM responde 302 para ela; em dev o `CERTIFICADOS_BASE_URL` aponta para produção. Chamadas de jornada/pedido a partir do local podem bater em produção: preferir o cenário de teste.

## Chamar as rotas

- **Bruno**: coleção em `api/` (não em `docs/bruno`), 8 requisições numeradas (`01 - Contexto do CD` … `08 - Health`), environments `dev` e `prd`. O `script:pre-request` do `collection.bru` assina o HMAC (`appId` = `canais-adk`, segredo na var secreta `ssoSecret`) e pula as duas rotas do navegador, que usam `Authorization: Bearer <token do link>` (var `tokenDoLink`). O `baseUrl` de dev do Bruno não é a URL real e o serviço é `internal`: apontar para o gateway (`https://api-dev.contabilizei.com.br/canais-certificado-digital`) ou para o local (`http://127.0.0.1:8080`).
- **Script**: `./scripts/cenario.sh` (padrão prd; `AMBIENTE=dev ./scripts/cenario.sh`) lê a credencial do `SSO_CLIENTES` no Secret Manager do próprio serviço pelo seu gcloud, ou de `CD_CLIENTE_ID`/`CD_CLIENTE_SECRET` em `.env.cenario` (modelo `.env.cenario.example`; não é o `SSO_APP_SECRET`). `CD_BASE_URL=http://127.0.0.1:8099` aponta para instância local.

## Cenário de teste (homologação)

Com `CENARIO_TESTE_ENABLED=true`, a empresa **`12996446000105`** (fixa em `cenario.entity.ts`, do time) responde com fontes fingidas escolhidas por rota; qualquer outro CNPJ vai para a fonte real.

```bash
POST /v1/cd/cenario?jornada=PENDENCIA_CNPJ_IRREGULAR&status_cd=ausente   # liga (campos na query, a assinatura cobre)
POST /v1/cd/cenario?jornada=CERTIFICADO_EMITIDO&status_cd=a_vencer&pedido_dias=400   # proativo: pedido antigo
GET  /v1/cd/cenario          # o que está ligado e quem ligou
POST /v1/cd/cenario/desligar # volta à fonte real
```

Campos: `jornada`, `cadastro`, `status_cd`, `solicitacao`, `fila`, `biometria`, `tipo_atendimento`, `ticket_pendencia`, `pedido_dias`. Expira em 12 h. ⚠️ Os efeitos de saída são reais (token no Firestore, fila no Redis, eventos no Pub/Sub acionando o zendesk-agents e templates na conversa do Zendesk; em prd é mensagem real para a empresa de teste). O caminho feliz precisa rodar ao menos uma vez com o cenário desligado.

## Testar pelo concierge

O fluxo ponta a ponta é pelo WhatsApp com o agente `concierge_experts` do canais-adk, para empresa liberada na flag `allow_concierge_experts_cd` (bots-api `shared/v2/flags-empresas`) — ver as notas do canais-adk e [[concierge-bots-api]]. O zendeskapp-concierge não tem ação de CD.
