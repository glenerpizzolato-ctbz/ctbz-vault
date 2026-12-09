---
name: seguranca-farol-bfla-bola
description: "Achados do Farol (P2) no microsservico-agrupamento-guias: sem autorização de entrada nas rotas de job, lote e exclusão (BFLA) e consultas de diagnóstico/guia sem verificar o dono (BOLA); rotas afetadas, chamadores e correção"
metadata:
  type: project
tags:
  - microsservico-agrupamento-guias
  - seguranca
  - farol
analisado_em: 2026-12-09
---

# Achados do Farol: BFLA e BOLA (2026-12-09)

Base comum: o serviço **não autentica nada na entrada**. O `SSOContextInitializeConfig` só inicializa o SSO em modo `STANDALONE` (para as chamadas de saída) e não há Spring Security, filtro nem interceptor; o `WebMvcConfigurer` só configura CORS aberto (`*`). A proteção é toda do Kong (`key-auth` + ACL única em `/agrupamento-guias`) e da rede do cluster (ver [[rota-pubsub-sem-autenticacao]]). Conferido em `master` @ `98f09d59`.

## BFLA: `fd:3870afc4905c…` (P2, média, A01/CWE-862)

- `GET /agrupamento-guias/reprocessa-erros` roda o job de reprocessamento.
- 9 `GET /notificacao/envia-lote/...` disparam e-mail/WhatsApp em lote: `grupo-guia/{experts,exp-sn,exp-lp,bp-lp}/{EMAIL,WHATSAPP}` e `diagnostico/envia-lote/bp`. As `experts/*` são legadas (esperam as crons exp-sn/exp-lp) e disparam dois jobs cada.
- `DELETE /guia` apaga controle de guia sem papel.
- Chamadores: Cloud Scheduler (`terraform/{dev,prd}/scheduler.tf`) e a coleção Bruno. Trocar GET por POST exige mudar o `scheduler.tf` no mesmo MR.
- Correção do Farol: auth deny-by-default com papel/escopo; jobs e lotes em POST só para a identidade do agendador; remover as rotas legadas; papel no `DELETE /guia`; no Kong, liberar só sub-rotas/métodos necessários por consumer.

## BOLA: `fd:0850b25953c5…` (P2, média, A01/CWE-639)

- `GET /notificacao/diagnostico` aceita `externalId` **ou** `cnpj` e os flags `considerarPeriodoBlackout`/`apenasCompetenciaAtual` (default `false`) vindos do cliente; devolve o diagnóstico de aumento de imposto de qualquer CNPJ.
- `GET /agrupamento-guias/enviou-notificacao-agrupamento/{tipo}/idEmpresa/{idEmpresa}` e `GET /guia/{id}` aceitam ids sequenciais sem escopo de tenant.
- Em `~/repositories`, nenhum outro repo cita essas rotas (só a coleção Bruno e os testes): os consumidores precisam ser levantados pelos logs antes de mudar o contrato.
- Correção do Farol: validar o token SSO do usuário e o dono do CNPJ/idEmpresa (404 se não for); se o diagnóstico atende link público, rota separada só com identificador aleatório com expiração, sem busca por `cnpj` e com as regras fixas no servidor.

## Andamento

- 2026-12-09: features abertas no BahCode, prioridade alta: `f1796840998253` (BFLA) e `f1796841001895` (BOLA). Sem card no Jira ainda.
- 2026-12-09: correção do BFLA no MR draft !106 (branch `fix/bfla-rotas-jobs-lote`, sem card no Jira). Remove as rotas legadas `experts/*` e o `DELETE /guia`; troca GET→POST nas 8 rotas de job/lote; `AutorizacaoRotasInterceptor` deny-by-default (`@SomenteAgendador` / `@AcessoViaGateway`, rota sem anotação = 403, teste `RegraDeAcessoNasRotasTest` trava rota nova sem regra); rotas do agendador exigem ID token OIDC do Cloud Scheduler (`oidc_token` da `sa-atendimento-canais-<env>`, audience = URL base do Kong, config em `contabilizei.autorizacao.agendador`). Ver "Como a autorização do agendador funciona" abaixo.
- 2026-12-09: BOLA corrigido no MR !107 (draft, branch `fix/bola-consultas-diagnostico-guia`). Consumidores levantados nos logs do Kong de prd (30 dias): diagnóstico só pelo `bots-api` (sempre `cnpj` + flags `true`), `enviou-notificacao-agrupamento` só pelo experts-service (`deck_heimdall_legacy_to_many_6dhgu344`), `GET /guia/{id}` sem chamada. Correção: `@ConsumidoresPermitidos(<rota>)` + `ConsumidorKongInterceptor` (lê o `X-Consumer-Username` que o key-auth do Kong sobrescreve; allowlist por rota em `contabilizei.seguranca.consumidores-permitidos`, fail-closed, 403), regras do diagnóstico fixas no servidor, busca por `externalId` removida e `GET /guia/{id}` removida. A anotação serve de base para o BFLA. Residual: chamada direta no cluster forja o header; o bot ainda escolhe o CNPJ (sugestão: mandar o telefone e conferir contra o destinatário).
- Achado relacionado, P3: mass assignment no `POST /notificacao` (bind direto da entidade `ControleNotificacao`).

## Como a autorização do agendador funciona (MR !106)

- O Cloud Scheduler manda `Authorization: Bearer <ID token>` (bloco `oidc_token`) e o Kong repassa: o `key-auth` usa `x-ctbz-api-gateway-token` com `hide_credentials: false` e não mexe no `Authorization`.
- A SA de pipeline (`vaultpipeline-kuber-*@atendimento-canais-<env>`) tem `cloudscheduler.admin` e `iam.serviceAccountUser` no projeto, então o `terraform-resources` consegue criar job com `oidc_token` da `sa-atendimento-canais-<env>`; não tem permissão para criar SA dedicada (precisaria do DevOps).
- Ninguém do time tem `serviceAccountTokenCreator` na `sa-atendimento-canais-<env>` (`gcloud auth print-identity-token --impersonate-service-account` dá PERMISSION_DENIED): disparo manual é `gcloud scheduler jobs run <job> --project atendimento-canais-<env> --location us-central1`. O `diagnostico/envia-lote/bp` não tem job, então ficou sem disparo manual.
- Local: subir com `CONTABILIZEI_AUTORIZACAO_AGENDADOR_AUDIENCE=32555940559.apps.googleusercontent.com` (aud do token do gcloud de usuário) e `CONTABILIZEI_AUTORIZACAO_AGENDADOR_CONTASPERMITIDAS_0_=<e-mail>`, e usar `gcloud auth print-identity-token` como `scheduler_token` no Bruno.
- `com.google.auth.oauth2.TokenVerifier` (google-auth-library 1.6.0, já transitiva do spring-cloud-gcp) valida assinatura/expiração/audience; o payload é `JsonWebToken.Payload` (em Kotlin, `JsonWebSignature.Payload` não resolve).
- Deploy: app e `scheduler.tf` precisam ir juntos e antes do dia 15 (as crons rodam de 15 a 19).
