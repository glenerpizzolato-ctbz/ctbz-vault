---
name: seguranca-keycloak-middleware-sem-assinatura
description: "Achado do Farol (P2, severidade crítica): o KeycloakMiddleware do bots-api usa keycloak.jwt.decode, que não valida a assinatura do JWT, e protege as rotas /bff (horários de atendimento e warning-messages)"
metadata:
  type: reference
tags:
  - bots-api
  - seguranca
  - farol
---

# KeycloakMiddleware decodifica o JWT sem validar assinatura

Achado do Farol `fd:092849ccdbd7…` (P2, score 2.8, severidade **crítica**, A07/CWE-287, IA "indício forte", exposição "Interna (confirmada)"). Em 2026-12-09 estava `Novo`, sem responsável, com status da IA `Ainda presente`.

- `src/infra/auth/keycloak/middleware.ts`: o `preHandler` síncrono chama `keycloak.jwt.decode(jwt)` da `keycloak-backend` (^5.1.0), confere só `isExpired()` e se `aud` inclui `experts-service`, e grava o conteúdo em `req.user`. Confirmado na `master` (2026-12-09).
- Na lib, `decode()` só faz o parse do payload; `verify()` valida online (chama o `userinfo` do realm) e `verifyOffline(token, cert)` valida a assinatura RS256 com a chave pública. O `Config.keycloak.url` só seria usado pelo `verify`.
- Consequência: um JWT forjado (qualquer assinatura, ou `alg: none`) com `aud: ["experts-service"]`, `exp` no futuro e papéis em `resource_access['experts-service'].roles` passa pelo middleware e pelo `hasRole`.
- Quem usa o middleware: `src/shared/business_hours/routes/business-hour.bff.ts` e `src/domain/ultimateai/warning-messages/warning-messages.bff.ts`, ambos registrados com prefixo `/bff`. O comentário do `warning-messages.bff.ts` diz que o gateway mapeia `/api/bots-api/*` para `/bff/*` (acesso pelo navegador). Então a exposição "Interna" do Farol provavelmente subestima o risco.
- O mesmo comentário registra que as rotas sem o prefixo `/bff` continuam existindo **sem autenticação**: a proteção depende de elas não estarem publicadas no gateway.
- O `middleware.spec.ts` mocka `keycloak.jwt.decode`, então os testes atuais não pegariam a troca.

## Correção sugerida pelo Farol

1. Tornar o hook `async` e usar validação de assinatura: `await keycloak.jwt.verify(jwt)` (online, uma chamada ao Keycloak por request) ou, melhor, validação OIDC/JWKS local (`jose`/`@fastify/jwt`) com `algorithms: ['RS256']`, `issuer` do realm `ctbz` e `audience: 'experts-service'`.
2. Testes com JWT de assinatura inválida e com `alg: 'none'` esperando 401.
3. Opcional: validar o JWT também no Kong para a rota `bots-api.bff.route`.

## Correção (2026-12-09, branch `fix/keycloak-jwt-signature`, [MR !166](https://gitlab.com/ctbz/experts/atendimento-canais/bots-api/-/merge_requests/166))

- O middleware passou a validar o JWT localmente com `jose` (`createRemoteJWKSet` em `<KEYCLOAK_URL>/realms/ctbz/protocol/openid-connect/certs` + `jwtVerify` com `algorithms: ['RS256']`, `issuer` e `audience: 'experts-service'`). `req.user`/`req.token` continuam iguais (o `Token` da `keycloak-backend` é montado só depois da verificação).
- `KEYCLOAK_URL`: em produção e dev o `bots-api` roda no **GKE**, e os ConfigMaps do `k8s-configmap` (`contabilizei-*-01/.../atendimento-canais-*/bots-api.yaml`) definem `KEYCLOAK_URL` (dev `kc-dev`, prd `kc.ctbz.com.br`). O Cloud Run `bots-api` está parado e não tem a variável: não usar ele para conferir env (erro cometido e corrigido em 2026-12-09). O default do código passou a depender de `isPrd()` só como defesa.
- Em 2026-12-09, `kc-dev` e `kc` publicavam o mesmo par de chaves no JWKS (kid `ah2CWxkJ…` RS256 `sig`), mas o `iss` difere, então o default por ambiente continua necessário.
- Um token RS256 forjado foi recusado contra o JWKS real de `kc-dev` (`ERR_JWS_SIGNATURE_VERIFICATION_FAILED`).

## Teste em dev (2026-12-09)

- A vulnerabilidade era explorável **pela internet**: a rota `bots-api.bff.route` do Kong (`api-dev.contabilizei.com.br/bots-api/bff/*`, e em prd `api.contabilizei.com.br/bots-api/bff/*`) não tem plugin de auth; um JWT `alg: none` recebia 200 em `GET /bots-api/bff/ultimate-ai/v1/warning-messages` em dev.
- **Armadilha do issuer**: o Keycloak põe no `iss` o host do login. O admin (`admin-dev-02`) loga por `entrar-dev.ctbz.com.br`, então o token real tem `iss https://entrar-dev.ctbz.com.br/realms/ctbz`. A 1ª versão, só com `kc-dev`, deu 401 no front (`ERR_JWT_CLAIM_VALIDATION_FAILED`, claim `iss`). A correção aceita `kc` + `entrar` por ambiente (`KEYCLOAK_ISSUER_URLS`).
- `kc`, `entrar`, `kc-dev` e `entrar-dev` publicam **a mesma chave de assinatura** (kid `ah2CWxkJ…`): só o issuer separa token de dev de token de prd. Qualquer validação de JWT do realm `ctbz` precisa checar `iss` por ambiente.
- Como subir um MR do bots-api em dev: na pipeline do MR, `service-account-dev` e depois `helm-deploy-gke-dev` (manuais). O rollout leva ~1–2 min depois do job.
- Evidências: `~/.local/share/bahcode/features/f1796840479512.doc/evidencias-dev-2026-12-09/`.

## Rodada 2 de testes (2026-12-10, `a3efdc8`)

- Dev: forjados (`alg: none`, HS256, RS256 com `kid` real, inventado e sem `kid`) → 401; telas do admin → 200; logs em `WARNING` só com `code`/mensagem/stack, sem claims. Documentado na sub-task PRD-182137.
- **Como testar o que não dá para provocar em dev** (Keycloak fora do ar, JWKS com duas chaves, token expirado com assinatura válida): harness local com o `KeycloakMiddleware` real + JWKS falso em `127.0.0.1` (`~/.local/share/bahcode/features/f1796840479512.doc/evidencias-dev-2026-12-10/harness-local.mts`). Rodar da raiz da worktree com `MODE=ok|two|500|hang npx tsx <arquivo>.mts <saida-tokens.json>`: o arquivo precisa ser `.mts` (o projeto é CJS e o `tsx` recusa top-level await em `.ts`) e ficar dentro do repo para o alias `src/*` resolver.
- Armadilhas: o `jose` só busca o JWKS de novo com `kid` desconhecido (cooldown 30 s) ou a cada 10 min, então trocar o modo do JWKS falso no meio não muda nada sem reiniciar; JWKS travado deixa cada request esperando 5 s (timeout padrão) antes do 503. Não usar `pkill -f <arquivo>` no mesmo comando que cita o arquivo (mata o próprio shell): matar pelo PID da porta (`ss -ltnp`).

## Achado irmão: `hasRole` fail-open (Farol `fd:b509c3ad…`, P3, conferido em 2026-12-11)

- Não resolvido na `master` (`54fff17`): `src/infra/auth/keycloak/helpers.ts` ainda chama `done()` quando falta `token`/`user` **ou** quando `!isPrd()` (bypass em dev do commit `552ed1c`); nenhum MR aberto mexe nisso.
- A parte "inerte em prod por `GCLOUD_PROJECT`" não procede: o ConfigMap de prd (`k8s-configmap`, `atendimento-canais-prd/bots-api.yaml`) define `GCLOUD_PROJECT: atendimento-canais-prd`, que é exatamente o que o `isPrd()` compara.
- Sob `/bff` o `KeycloakMiddleware` já devolve 401 sem token, então o fail-open não abre nada ali; o risco está nas rotas sem prefixo (`BusinessHourRoutes`/`BusinessHourOverrideRoutes`, registradas sem middleware), onde o `hasRole` deixa passar qualquer request. A proteção delas depende de não estarem publicadas no Kong.
- Exposição real das rotas sem `/bff` (2026-12-11): no Kong (`kong-config/prd/atendimento-canais/bots-api/bots-api.yml`) a `bots-api.route` (`/bots-api`, em `api.contabilizei.com.br` e `api-gateway.ctbz.prd`) exige `key-auth` + `acl` de 9 consumers (Ultimate, contabilizei-agents, aida-back, atendimento-zendesk, experts-nfs…). Nos logs do pod a URL aparece como `bots-api.atendimento-canais-prd.svc.cluster.local` mesmo para chamadas que passaram pelo Kong (é o host do upstream), então isso **não** prova chamada direta sem Kong; acesso direto de outro pod só seria possível sem NetworkPolicy (não conferido). Pelo Kong, o `hasRole` deixa passar `POST /shared/v1/business-hours/schedule`, `POST .../overrides` e `DELETE .../overrides/:id` sem JWT.
- Consumidores (conferido no código e em 60 dias de log de prd): todas as escritas de horário vêm do `experts-admin` pelo navegador via `/bff` (com JWT); o `contabilizei-agents` só faz `GET /shared/v1/business-hours/{flow}/status` (sem `hasRole`). Corrigir o `hasRole` (401 sem token, sem bypass fora de prd) não quebra ninguém em prd; em dev, quem usa a tela de horários do experts-admin precisa do papel `horarios-atendimento*.editor` no `kc-dev`.
- Decisão de modelo (2026-12-11, conversa com o usuário): autenticação de máquina fica no Kong (apikey + ACL), e o serviço só valida usuário na `/bff`. Nesse modelo, o `hasRole` deixar passar sem JWT nas rotas sem `/bff` é esperado; o ajuste, se houver, é no Kong (restringir por path/consumer), não no `helpers.ts`.

## Situação do `fd:b509c3ad…` após a Fase 1 do Kong (conferido em 2026-12-14)

- O !718 (Fase 1 do [[PRD-182418]]) foi aplicado em prd em 2026-12-14 às 14:25 UTC, no deploy do pipeline 3196440107 (`063d89ad`, que contém o merge `3928964c`). No log do Kong de prd, depois do deploy, nenhum consumer legítimo levou 403.
- **A Fase 1 não fecha o achado**: os 10 consumers continuam no grupo `bots-api` da catch-all `bots-api.route` (`/bots-api`, todos os métodos). A `bots-api.horarios-leitura.route` só cobre `GET`, então `POST .../business-hours/schedule`, `POST .../overrides` e `DELETE .../overrides/:id` caem na catch-all e qualquer consumer passa sem JWT. As escritas só deixam de ser acessíveis por S2S na Fase 2 (remover a catch-all).
- Em 2026-12-14 às 09:26 havia um pedido de status `Em correção → Resolvido` no Farol esperando o segundo aprovador. O formulário "Registrar teste" pede `Resultado` (Explorável confirmado, Explorável com restrições, Não reproduzido, Mitigado por controle compensatório, Falso positivo), `Comentário` e um anexo opcional (png, jpg, pdf, txt ou md, até 5 MiB).
- 2026-12-15: comentário registrado no achado (já `Resolvido`, aprovado por Lucas Veríssimo em 14/12 às 19:59) com os dois MRs do kong-config (!718 Fase 1, !738 Fase 2) e a ideia da solução: rotas por permissão com ACL por consumer, sem a catch-all, escritas de horários e avisos só pela `/bff` com JWT, `/infra/v1/cache` só para o consumer do Bruno.
- 2026-12-15 (depois): comentário de correção no Farol (comentários não são editáveis): o aida-back grava e remove exceções de horário por S2S na `bots-api.horarios-excecoes-escrita.route` (ACL só do `aida-back-to-bots-api`), achado na revisão do !738; `POST .../schedule` e o CRUD de avisos seguem só pela `/bff`.
