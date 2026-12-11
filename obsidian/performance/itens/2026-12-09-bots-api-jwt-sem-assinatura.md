---
name: 2026-12-09-bots-api-jwt-sem-assinatura
description: "bots-api: KeycloakMiddleware aceitava JWT forjado (decode sem assinatura) nas rotas /bff; correção com validação JWKS e armadilha do KEYCLOAK_URL de prd"
metadata:
  type: project
tags:
  - performance
titulo: "bots-api: JWT forjado aceito nas rotas /bff (Farol P2 crítico)"
data: 2026-12-09
periodo: 2026QD3
categorias: [seguranca]
impacto: alto
fontes: ["[[seguranca-keycloak-middleware-sem-assinatura]]"]
---

# bots-api: JWT forjado aceito nas rotas /bff

## Contexto

Achado do Farol (P2, severidade crítica, A07/CWE-287): o `KeycloakMiddleware` do `bots-api` só decodificava o JWT, sem validar a assinatura. Qualquer token forjado com `aud: experts-service` passava pela autenticação e pelo `hasRole` das rotas `/bff` (horários de atendimento e mensagens de aviso), que o gateway expõe ao navegador em `/api/bots-api/*`.

## O que fiz

- Troquei o `decode` por validação local via JWKS do realm (`jose`, RS256, issuer e audience), sem chamada ao Keycloak por request e mantendo o contrato de `req.user`/`req.token`.
- Tornei o default do `KEYCLOAK_URL` dependente do ambiente (defesa: hoje o ConfigMap do GKE já define a variável).
- Testes de todos os vetores (assinatura de outra chave, `alg: none`, aud/issuer errados, expirado) e conferência contra o JWKS real.

## Resultado

Fecha a falsificação de identidade/papel nas rotas `/bff`. A vulnerabilidade foi reproduzida em dev pela internet pública (token `alg: none` recebia 200 em `api-dev.contabilizei.com.br/bots-api/bff/...`).

## Evidências

- Teste em dev antes/depois (forjado 200 → 401; token real 200; regressão de issuer `entrar-dev` achada e corrigida antes de prd): `~/.local/share/bahcode/features/f1796840479512.doc/evidencias-dev-2026-12-09/evidencias.md`

- MR: https://gitlab.com/ctbz/experts/atendimento-canais/bots-api/-/merge_requests/166
- [[seguranca-keycloak-middleware-sem-assinatura]]

## Desdobramento (2026-12-11): permissões por consumidor no Kong

- Achado irmão do Farol (`hasRole` fail-open, P3): análise mostrou que a metade "inerte em prod por `GCLOUD_PROJECT`" não procede e que, no modelo do time (máquina autenticada no Kong, usuário na `/bff`), o fail-open é esperado; o risco real é a ACL única do Kong.
- Levantei pelo log do Kong de prd o uso real dos 10 consumers do bots-api: só 18 de 120 combinações consumidor × grupo de rotas são usadas. Publiquei o mapa e um decK proposto (8 rotas com grupo ACL próprio, rollout em 2 fases) em [[bots-api-kong-permissoes]]. Achado à parte: kill switch do Redis acionado à mão com a apikey de um serviço.
- **Daily de 11/12/2026, 11:00:** relatei ao time vários achados do Farol desse tipo, explicando que o Farol está certo em parte (as permissões precisam ficar mais restritas), mas que a restrição por sistema chamador se faz no Kong e não no serviço. Virou padrão ([[permissao-por-consumer-no-kong]]), regra no `AGENTS.md` do `kong-config` (MR !717) e nas instruções de IA.
