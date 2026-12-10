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
- 2026-12-09: card **PRD-182020** (Demanda Técnica, épico PRD-165450 CTS Eng Canais) criado por Rafael Maestro às 16:39, cobrindo os 3 achados do Farol (BFLA `fd:3870afc4…`, BOLA `fd:0850b259…` e mass assignment P3 `fd:25592f72…`), labels `vulnerabilidade-farol`/`farol-P2`, responsável SVC - Bolt (análise concluída às 16:51, sem MR do Bolt). Os MRs !106 (BFLA) e !107 (BOLA) ainda não citam o card.
- 2026-12-09: card dividido em 3, um por achado: [[PRD-182020]] ficou com o BFLA (!106), [[PRD-182054]] com o BOLA (!107, responsável Glener) e [[PRD-182055]] com o mass assignment P3 (sem responsável). Ligados entre si com Relates; épico PRD-165450, Quarter 2026-QD3.
- Achado relacionado, P3: mass assignment no `POST /notificacao` (bind direto da entidade `ControleNotificacao`).

## Como a autorização do agendador funciona (MR !106)

- O Cloud Scheduler manda `Authorization: Bearer <ID token>` (bloco `oidc_token`) e o Kong repassa: o `key-auth` usa `x-ctbz-api-gateway-token` com `hide_credentials: false` e não mexe no `Authorization`.
- A SA de pipeline (`vaultpipeline-kuber-*@atendimento-canais-<env>`) tem `cloudscheduler.admin` e `iam.serviceAccountUser` no projeto, então o `terraform-resources` consegue criar job com `oidc_token` da `sa-atendimento-canais-<env>`; não tem permissão para criar SA dedicada (precisaria do DevOps).
- **Quem gera token da `sa-atendimento-canais-<env>`** (conferido em 10/12/2026): o `serviceAccountTokenCreator` está no **projeto** `atendimento-canais-<env>`, então vale para essa SA. Em prd: SAs de runtime (`vault*@contabilizei-prod-01`) de atendimento-canais, bots-api, contato-service, email-service, survey-service e zendesk-proxy, compute default, agente do Pub/Sub e as SAs de pipeline cloudrun/terraform; em dev também o `firebase-adminsdk`. Todas passam no `@SomenteAgendador`. Correção definitiva: SA dedicada só para o Scheduler (pendência comentada no PRD-182020, depende do DevOps).
- Job pausado `ms-agrupamento-guias-cron-notify-diagnostico-bp` (commit `3ef70b92`) serve só para disparar o `diagnostico/envia-lote/bp` na mão. **O Scheduler não roda job pausado** (`FAILED_PRECONDITION: Job.state must be ENABLED for RunJob`, visto em dev em 10/12/2026): o disparo é `resume` → `run` → `pause`. O comentário do `scheduler.tf`, a doc do Bruno e a descrição do !106 dizem só `run` e precisam de ajuste.
- 2026-12-10: !106 mergeado (`d3cbb382`) e publicado em dev (pipeline do master; prd manual pendente). E2E em dev passou (45/46 da regressão das notificações, a falha é o SN-11 conhecido; negativas de auth OK). Evidências na PRD-182149.
- Teste que prova o registro do interceptor: `AutorizacaoRotasContextoTest` (`@WebMvcTest` + `@Import` do `WebMvcConfigurer`, interceptor, validador e properties; deps do controller como beans mockk num `@TestConfiguration`, porque o repo não tem springmockk).
- Usuários do time não têm `serviceAccountTokenCreator` direto (`gcloud auth print-identity-token --impersonate-service-account` dá PERMISSION_DENIED): disparo manual é `gcloud scheduler jobs run <job> --project atendimento-canais-<env> --location us-central1`. O `diagnostico/envia-lote/bp` não tem job, então ficou sem disparo manual.
- Local: subir com `CONTABILIZEI_AUTORIZACAO_AGENDADOR_AUDIENCE=32555940559.apps.googleusercontent.com` (aud do token do gcloud de usuário) e `CONTABILIZEI_AUTORIZACAO_AGENDADOR_CONTASPERMITIDAS_0_=<e-mail>`, e usar `gcloud auth print-identity-token` como `scheduler_token` no Bruno.
- `com.google.auth.oauth2.TokenVerifier` (google-auth-library 1.6.0, já transitiva do spring-cloud-gcp) valida assinatura/expiração/audience; o payload é `JsonWebToken.Payload` (em Kotlin, `JsonWebSignature.Payload` não resolve).
- Deploy: app e `scheduler.tf` precisam ir juntos e antes do dia 15 (as crons rodam de 15 a 19).
- 2026-12-10: MR !107 rebaseado sobre o BFLA (já na master), título com PRD-182054 e liberado de draft. **Correção do levantamento**: o diagnóstico é chamado por `externalId` sim, no retorno do ativo do dia 15 (1808 chamadas de 16 a 19/11, flags `false`); o levantamento de 09/12 só leu o log em JSON do Kong, que começa em 25/11 (ver [[kong-prd-logs-formato]]). A busca por `externalId` foi mantida (sem regra de data, como antes); só o `cnpj` ganhou regras fixas. Os dois interceptors convivem: `AutorizacaoRotasInterceptor` (BFLA) e depois `ConsumidorKongInterceptor`; as rotas da allowlist levam `@AcessoViaGateway` + `@ConsumidoresPermitidos`.
- 2026-12-10: MR !107 validado em dev (deploy do pipeline do commit `afd8cf01`). Direto pelo Kong com a chave do Bruno e pelo bots-api (`/bots-api/ultimate-ai/v1/guias-impostos/diagnostico/text`, coleção `docs/bruno` do bots-api): `externalId` 200, `cnpj` 404 no blackout (dias 1 a 14), sem parâmetros 400, `GET /guia/1` 404, job por GET 405, `X-Consumer-Username` forjado é sobrescrito pelo Kong. O experts-service só chama a `enviou-notificacao-agrupamento` do dia 15 em diante (`should-schedule.service.ts`), então não dá para acioná-lo antes disso. Massa em dev: o banco quase não tem diagnóstico ligado a notificação; criar uma linha em `controle_notificacao` (status `SUCESSO`, `external_id`, `diagnostico_aumento_imposto_id`) com `motivo` nulo, porque `motivo` é o enum `NotificacaoErros` e um valor livre quebra a leitura.
- 2026-12-10: comparativo de onde manter a checagem de consumer (serviço, Kong ou os dois) em [[permissoes-consumer-agrupamento-guias]].
- 2026-12-10: o !107 foi mergeado (merge `689ab83e`) e, a pedido, revertido inteiro no MR !108 (branch `revert/PRD-182054-mr-107`, sub-task PRD-182253) enquanto se decide se a permissão por consumer fica no Kong por rota, no serviço ou nos dois. Com o revert, o BOLA volta a valer; a regra de acesso do BFLA fica.
- 2026-12-10: conferido o que o Farol pede. O achado BOLA (`fd:0850b259…`) não pede checagem de consumer nem no Kong nem no serviço: pede validar o **token do usuário (SSO)** e o dono do CNPJ/idEmpresa no servidor (404 se não for dono) e, para link público, identificador aleatório com expiração. A sugestão de "serviço deny-by-default **e** Kong segregando sub-rotas por consumer" é do achado BFLA (`fd:3870afc4…`, PRD-182020). Decisão do usuário: permissão por consumer fica só no Kong ([[permissao-por-consumer-no-kong]]).
- 2026-12-10: achado BOLA (`fd:0850b259…`) fechado no Farol como **Falso positivo** (pedido do Glener, aprovado pela Segurança às 15:48), com justificativa e comentário: rotas só acessíveis por sistemas (key-auth + ACL no Kong), diagnóstico só pelo bot (externalId da conversa; CNPJ só depois da autenticação do cliente no bot), `enviou` só pelo experts-service, `/guia/{id}` sem chamadas. A rota da Ultimate no bots-api é `bots-api.route` (key-auth `x-ctbz-api-gateway-token` + ACL `bots-api`, consumer `ultimate-ai-to-bots-api`, `kong-config/prd/atendimento-canais/bots-api/bots-api.yml`). Como contestar: [[farol-mudar-status-achado]].
