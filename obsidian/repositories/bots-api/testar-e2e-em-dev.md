---
name: bots-api-testar-e2e-em-dev
description: "Como chamar as rotas do bots-api em dev para teste E2E: o gateway (Kong) só expõe algumas rotas e o token do Bruno de dev dá 403; o caminho é kubectl port-forward no cluster privado (VPN) e o banco pelo proxy dev_atendimento_canais_bots_api"
metadata:
  type: reference
tags:
  - bots-api
  - testes
  - dev
criado_em: 2026-12-21
---

# Testar o bots-api em dev (E2E)

## Pelo gateway não dá para tudo

- O Kong de dev (`kong-config`, `dev/atendimento-canais/bots-api/bots-api.yml`) só expõe as rotas que a Ultimate usa (ex: `check-warning-message`) e o `/bots-api/bff` (Keycloak). CRUD como o de `warning-messages` não passa pelo gateway: `404 no Route matched`.
- Em 21/12/2026 o token `DECK_BRUNO_EXPERTS_TO_BOTS_API_dev` do `docs/bruno/.env` recebia `403 You cannot consume this service` até no `/healthz`: a chave não é a do consumidor `bruno-experts-to-bots-api` publicado (401 seria chave inválida; 403 é ACL). Atualizar o `.env` com a chave certa antes de usar o Bruno em dev.

## Direto no serviço (recomendado para E2E)

1. VPN conectada (cluster privado).
2. `gcloud container clusters get-credentials contabilizei-private-cluster-dev-01 --zone us-central1-a --project contabilizei-dev-01`
3. `kubectl -n atendimento-canais-dev get deploy bots-api -o jsonpath='{range .spec.template.spec.containers[*]}{.image}{"\n"}{end}'` para conferir a versão no ar (a imagem é `bots-api:<version do package.json>`).
4. `kubectl -n atendimento-canais-dev port-forward svc/bots-api 18080:80` e chamar `http://localhost:18080/<rota>` sem header de auth (as rotas sem `/bff` não têm autenticação de usuário). `/bff/...` sem token responde 401.
5. Derrubar o port-forward no fim.

## Banco

Serviço `dev_atendimento_canais_bots_api` (proxy `sql_atendimento_dev`, porta 5433). Migrations aplicadas em `drizzle.__drizzle_migrations` (o `created_at` é o `when` do journal, não a hora em que rodou).

## Exemplo

E2E dos avisos por plano (PRD-183808, 23 cenários: criação por plano, 409 por plano, check com `bp`/`experts`, 400, edição sem `plan`, invalidação de cache), com o script e as evidências no comentário do Jira. Ver [[avisos-chatbot-bots-api]].
