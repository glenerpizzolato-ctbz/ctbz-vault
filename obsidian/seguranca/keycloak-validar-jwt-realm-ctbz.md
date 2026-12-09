---
name: keycloak-validar-jwt-realm-ctbz
description: "Como validar um JWT do Keycloak (realm ctbz) num serviço: JWKS + RS256 + aud + iss por ambiente; o iss muda com o host do login (kc x entrar) e dev e prd assinam com a mesma chave"
metadata:
  type: reference
tags:
  - seguranca
  - keycloak
  - jwt
---

# Validar JWT do Keycloak (realm `ctbz`)

- **Nunca só decodificar** (`keycloak-backend` `jwt.decode`, `jsonwebtoken.decode`): não confere assinatura; um token `alg: none` passa. Validar com JWKS: `jose` `createRemoteJWKSet(<host>/realms/ctbz/protocol/openid-connect/certs)` + `jwtVerify` com `algorithms: ['RS256']`, `audience` do client e `issuer`.
- **O `iss` depende do host usado no login.** O mesmo realm responde por `kc-dev`/`entrar-dev` (dev) e `kc`/`entrar` (prd), e cada host emite tokens com o próprio `iss` (`https://<host>/realms/ctbz`). O login dos admins (`admin-dev-02`, `admin`) passa por `entrar(-dev)`. Aceitar só `kc` quebra o front (visto no `bots-api` em 2026-12-09: 401 com `ERR_JWT_CLAIM_VALIDATION_FAILED`, claim `iss`). Aceitar a lista dos dois hosts do ambiente.
- **Dev e prd assinam com a mesma chave** (kid `ah2CWxkJ…` nos quatro JWKS, conferido em 2026-12-09). Só o `iss` impede que um token de dev seja aceito em prd: a lista de issuers precisa ser a do ambiente, nunca a união dos dois.
- Exemplo implementado: [[seguranca-keycloak-middleware-sem-assinatura]] (`bots-api`, MR !166).
