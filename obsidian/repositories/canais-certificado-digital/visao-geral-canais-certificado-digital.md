---
name: visao-geral-canais-certificado-digital
description: "canais-certificado-digital: serviço Fastify em Cloud Run (atendimento-canais, ingress internal) que dá ao concierge do WhatsApp (canais-adk) o contexto do certificado digital, a biometria do responsável, a fila expressa por vídeo e o link de uso único do Webview para o cliente definir a senha e criar o pedido; HMAC entre serviços, estado no Firestore aida-memoria, eventos no Pub/Sub e acompanhamento por BullMQ"
metadata:
  type: reference
tags:
  - canais-certificado-digital
  - certificado-digital
  - concierge
repositorio: canais-certificado-digital
criado_em: 2026-12-14
retrato: "master 948a1aa (2026-12-04), versão 0.1.34"
---

# canais-certificado-digital: visão geral

Serviço de **certificado digital do concierge** (agente `concierge_experts` no `canais-adk`, ver [[ecossistema-concierge]]). Concentra o que o agente precisa para conduzir a renovação/emissão do CD no WhatsApp **sem passar pelo aida-back**: ler o estado do CD e da jornada, decidir virtual x presencial pela biometria, colocar o cliente na fila da validação por vídeo e gerar o link do Webview onde o cliente define a senha, repassada ao `contabilizei-certificados` para criar o pedido. O README do repo é longo e é a fonte; aqui fica o mapa.

**Não tem tela nem é chamado pelo zendeskapp-concierge**: no app, o tópico "Certificado" está desligado ([[visao-geral-zendeskapp-concierge]]).

## Stack

Node 24, TypeScript, Fastify 5 + zod, pnpm 12, Biome, Vitest, esbuild. Monolito modular "flat-by-aggregate" (`src/certificado-digital/<conceito>/`, `src/shared/`), validado por `pnpm arch:check`. Fontes externas atrás de `*.port.ts` com `*.client.ts`; resiliência com cockatiel (timeout → circuit breaker → 1 retry, e zero retry onde a chamada tem efeito).

## Rotas

Envelope `{"data": …}` / `{"error": {"code","message","traceId"}}`; quem consome decide por `error.code`.

| Rota | Auth | O que faz |
| --- | --- | --- |
| `GET /v1/cd/{cnpj}/contexto` | HMAC | `status_cd` (AUSENTE/VENCIDO/A_VENCER ≤30 dias/VIGENTE), `validade`, `dias_para_vencimento`, `certificadora`, **`is_experts`** (`categoriaPlano` contém `EXPERT`), `jornada_status` (26 valores da fonte + INDISPONIVEL/DESCONHECIDO), `possui_pedido_ativo`, `pedido_criado_em`, `pedido_antigo`, `tipo_atendimento`, `pendencia`. Devolve fato, não decisão (a política fica no canais-adk), exceto `pedido_antigo`. Falha de fonte nunca vira `AUSENTE` |
| `GET /v1/cd/{cnpj}/biometria` | HMAC | `tem_biometria` (`null` = indeterminado → transbordar) e `informou_cnh`; resolve o CPF do sócio responsável no monolito (CPF não entra em log); 422 `socio_indefinido` |
| `POST /v1/cd/{cnpj}/fila-expressa` | HMAC, sem corpo | põe na fila da validação por vídeo e devolve `link`. **Destrutiva** na fonte (cancela agendamento, muda a jornada, sem idempotência): travas nossas de horário (seg–sex 09:00–17:30 SP → 422 `fora_do_horario`), jornada `SOLICITACAO_CRIADA` (senão 422 `jornada_nao_permite`) e trava por CNPJ; orçamento de 9 s |
| `POST /v1/cd/{cnpj}/webview-link` | HMAC, sem corpo, `X-Session-Id: conversationId-ticketId` opcional | gera link de uso único `…/webviews/#/certificado-senha?token=…` (token no fragmento), `expira_em` (30 min), `token_id`; publica `link-gerado` |
| `GET /v1/cd/{cnpj}/webview-link/{token_id}` | HMAC | estado do link: ENVIADO/ABERTO/EXPIRADO/CONCLUIDO, `resultado` (PEDIDO_CRIADO/ERRO), `chave_erro`, `http_status`, `mensagem_erro` (texto não confiável, senha mascarada) |
| `GET /v1/cd/webview-link/verificar` | `Bearer <token do link>` (navegador) | valida o link sem consumir (404/410/409) |
| `POST /v1/cd/webview-link/consumir` | `Bearer <token do link>` | recebe `{senha, confirmouSenhaSalvaLocalSeguro}` (8–14 alfanuméricos com maiúscula, minúscula e número), trava o CNPJ, rechecagem da jornada (`SOLICITACAO_NAO_INICIADA`/`ELEGIVEL_RENOVACAO`), valida o cadastro, chama `POST /v2/aquisicao/iniciar-solicitacao`, grava e consome o token na mesma transação, publica `senha-enviada`. Teto de 5 senhas recusadas por link |
| `POST /v1/cd/cenario?…`, `GET /v1/cd/cenario`, `POST /v1/cd/cenario/desligar` | HMAC | só com `CENARIO_TESTE_ENABLED`: troca o cenário fingido da empresa de teste `12996446000105` (Redis, 12 h) |
| `GET /health/live`, `/health/ready` | nenhuma | sondas |

Assinatura HMAC `Authorization: CONTABILIZEI {appId}:{assinatura}` + `x-contabilizei-date` (janela de 5 min), canônico `verbo\ndata\ncontent-type\nmd5(corpo vazio)\npath\nquery` (`src/shared/sso/`). Rotas assinadas recusam corpo (a assinatura não cobre o corpo). Entrada fail-closed por `SSO_CLIENTES` (`{appId: segredo}`; hoje só `canais-adk`).

## Quem chama

- **canais-adk** (agente `concierge_experts`, skill de CD): todas as rotas assinadas, como appId `canais-adk` — `src/infra/clients/certificado-digital/certificado-digital.client.ts`. Liberação da skill por empresa pela flag `allow_concierge_experts_cd` do bots-api (`src/domain/feature-flags/cd-skill.switch.ts` do canais-adk) e `CD_SKILL_ROLLOUT_PCT` (README: 0 em prd, só allowlist).
- **webviews-frontend** (navegador do cliente): `verificar` e `consumir`, pelo host público.
- **zendesk-agents**: consome os eventos (tópicos e subscriptions declarados no Terraform dele, `terraform/{dev,prd}/pubsub.certificado-digital.tf`, segundo o README) para acordar a conversa ou mandar template.

## Fontes e estado

- Monolito: `GET {MONOLITO_BASE_URL}/empresa/auth/cnpj?auth_token=&cnpj=` (validade em `Configuracao.dataValidadeCertificado`, certificadora, plano, sócio responsável).
- contabilizei-certificados (App Engine, HMAC): `GET /v2/jornada/{cnpj}/status`, `GET /v2/biometria/consultar/{cpf}` e `consultar-soluti/{cpf}`, `POST /v2/entrevista/atendimento-expresso/iniciar/{cnpj}`, `POST /v2/aquisicao/iniciar-solicitacao`.
- Firestore database **`aida-memoria`** no projeto `GOOGLE_CLOUD_PROJECT` (`aida-stg`/`aida-prd`): coleções `cd_webview_tokens` (indexada pelo SHA-256 do token), `cd_travas_cnpj`, `cd_idempotencia`. Sem TTL (crescem sem limite, dívida registrada).
- Pub/Sub no projeto `GCLOUD_PROJECT` (`atendimento-canais-dev/prd`): `canais-certificado-digital.bcast.webview.link-gerado`, `…bcast.webview.senha-enviada`, `…bcast.pedido.status-alterado` (payload `{cnpj, token_id, session_id}`; só sai com `X-Session-Id`).
- Redis do time (`atendimento-canais-redis`): fila BullMQ do acompanhamento do pedido (5, 10, 15 min, 1 h e de hora em hora por 72 h; publica `status-alterado` a cada mudança; só `CERTIFICADO_EMITIDO` encerra) e o cenário de teste.

## Onde roda

Cloud Run `canais-certificado-digital-dev` (`atendimento-canais-dev`) e `canais-certificado-digital-prd` (`atendimento-canais-prd`), região `us-central1`, **ingress `internal`** e `ALLOW_UNAUTHENTICATED=true` (conferido no `gcloud run services list` em 2026-12-14). A borda é o Kong: `api-dev.contabilizei.com.br/canais-certificado-digital` / `api.contabilizei.com.br/canais-certificado-digital` (bases do `scripts/cenario.sh`); o README diz que no host público só existem `verificar` e `consumir` e que o canais-adk chama pelo interno (`api-gateway.ctbz.prd`) — conflito com o script, ver Pendências. Deploy pelo componente `ctbz/devops/recursos/pipeline`, customização em `custom/ctbz/experts/atendimento-canais/canais-certificado-digital{,.dev,.prd}.yml` do repo `pipeline` (job manual; `--set-env-vars`/`--set-secrets` substituem a lista inteira). Ainda não aparece no catálogo [[cloud-run-servicos]] (gerado em 2026-10).

Secrets: `<projeto>_CANAIS_CERTIFICADO_DIGITAL_SSO_APP_SECRET`, `<projeto>_CANAIS_CERTIFICADO_DIGITAL_SSO_CLIENTES`, `<projeto>_SSO_TOKEN_PLATAFORMA_MONOLITO`. Pendência do README: o `SSO_APP_ID` ainda usa credencial emprestada do `aida-back`, o que força o `CERTIFICADOS_BASE_URL` de dev a apontar para produção.

## Flags e config

`ACOMPANHAMENTO_ENABLED` (sobe fila e worker; exige Redis, min-instances ≥ 1 e CPU sempre alocada), `CENARIO_TESTE_ENABLED` (rotas de cenário; mesmo desenho em dev e prd, efeitos de saída reais), `CD_WEBVIEW_TOKEN_MIN` (30), `HTTP_TIMEOUT_MS` (5000), `APLICACAO_ORIGEM` (default `CONTADOR_INTELIGENTE_WHATSAPP`), `REDIS_HOST`, `REDIS_SENTINEL_ENABLED`. Schema em `src/shared/config/env.ts`: variável faltando derruba o boot.

## Plano

`is_experts` é só informação no contexto (regra `categoriaPlano` contém `EXPERT`); quem decide quem é atendido é o canais-adk. O README registra que "plano_elegivel" não tem regra definida em nenhum repositório; a fonte pode recusar no `consumir` com 422 `nao_elegivel` (inclui "plano não elegível"). Ver [[planos-e-funcionalidades]].

## Pendências e divergências

- Base do Bruno de dev (`api/environments/dev.bru`) é `https://canais-certificado-digital-dev.a.run.app`, que não é a URL real (`…-vl3ajw2yiq-uc.a.run.app`) e de qualquer forma o ingress é `internal`: de fora da VPC, usar o gateway.
- README (host público só com as rotas do navegador) x `scripts/cenario.sh` (chama as rotas assinadas em `api[-dev].contabilizei.com.br`): não conferido qual vale hoje.
- Sem alertas criados; telemetria só por log (`ia_cd.*`).

## Relacionadas

[[rodar-e-testar-canais-certificado-digital]] · [[dependencias-canais-certificado-digital]] · [[ecossistema-concierge]] · [[concierge-bots-api]]
