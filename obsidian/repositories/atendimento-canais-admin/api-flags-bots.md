---
name: atendimento-canais-admin-api-flags-bots
description: Rotas /api/bots/flags do atendimento-canais-admin (listar, ligar/desligar por CNPJ, lote e export), autenticação por JWT do Keycloak e onde está a collection pronta
metadata:
  type: reference
tags: [atendimento-canais-admin, bots-api, flags, bruno]
---

# API de flags dos bots (admin)

Rotas em `src/routes/api/bots/flags.*.tsx`, que repassam para a bots-api (`src/server/clients/bots-api/bots-api.api.ts`):

| Método | Rota | O que faz |
| --- | --- | --- |
| GET | `/api/bots/flags/:cnpj[?phone=]` | flags da empresa (array de strings), filtradas pelo escopo de tags de quem chama |
| POST / DELETE | `/api/bots/flags/:cnpj/:flag[?phone=]` | liga / desliga a flag para a empresa |
| POST / DELETE | `/api/bots/flags/bulk/:flag` | lote, body `{ "cnpjs": [...] }` (não vazio) |
| GET | `/api/bots/flags/export/:flag` | `{ flag, total, cnpjs, truncado }` |

- **Auth por fora da tela**: `Authorization: Bearer <JWT do Keycloak, realm ctbz>`, copiado do header de qualquer chamada `/api/...` em https://admin.ctbz.com.br (DevTools > Network). Sem token ou inválido, a rota responde **302** para o admin (não 401). O token expira em poucos minutos.
- **Permissão**: chave `bots.flags`; escrita e export checam também se a tag está no escopo (403). Erros da bots-api e body inválido no lote voltam **502**.
- Escritas e export gravam na [[auditoria]] com o e-mail do JWT.
- O repo não tem `docs/bruno` (front). Uma collection Bruno + Postman avulsa foi gerada em 2026-12-07 em `~/Downloads/admin-bots-flags-collection.zip` (ambientes `prd` e `local`, variável secreta `jwt_token`).

## Armadilha: "Erro ao adicionar flag" em Gerenciar por CNPJ (23/12/2026)

- **Sintoma:** adicionar uma flag num CNPJ dá o toast "Erro ao adicionar flag" (502 do admin); consultar, remover e a adição em massa funcionam.
- **Causa:** `BotsApiClient.addFlag` faz `POST` sem body para `https://api.contabilizei.com.br/bots-api/...`, e a Azion barra POST vazio com 400 HTML ([[azion-waf-bloqueia-body]]). A chamada não chega ao load balancer, ao Kong nem à bots-api. Nos 29 dias até 23/12, os 9 POSTs individuais encontrados no log do admin deram 502 (o primeiro em 11/12).
- **Agravante:** o `catch` de `flags.$cnpj.$flag.tsx` descarta o erro sem logar, então o status 400 não aparece em lugar nenhum.
- **Contorno:** aba Adição Massiva com o CNPJ (o POST leva body JSON).
- **Corrigido em prd em 23/12/2026** (MR !312, PRD-184388): body `{}` e log do motivo da falha (`jsonPayload.log="bots-flags-http"`). Testado pela tela em prd, evidências na PRD-184392. Para provocar uma falha sem gravar: `POST /api/bots/flags/:cnpj/:flag?phone=abc` (a bots-api recusa com 400).
- **Dev não reproduz o bloqueio:** a Azion de `api-dev` deixa passar `POST` vazio.
- **Dev:** a `BOTS_API_KEY` do `.env` local só tem leitura de flags; escrita dá 403 da ACL do Kong, então a gravação não é testável localmente com ela.
