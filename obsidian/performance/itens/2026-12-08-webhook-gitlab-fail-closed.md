---
name: 2026-12-08-webhook-gitlab-fail-closed
description: "Correção do achado P1 do Farol no webhook-gitlab (/webhook fail-open sem GITLAB_SECRET_TOKEN), junto com os P2 (comparação não constante) e P3 (threadKey sem encoding)"
metadata:
  type: project
tags:
  - performance
titulo: "webhook-gitlab: /webhook fail-closed e três achados do Farol (P1, P2, P3) num MR"
data: 2026-12-08
periodo: 2026QD3
categorias: [seguranca]
impacto: medio
fontes: ["[[seguranca-token-webhook]]"]
---

# webhook-gitlab: /webhook fail-closed e três achados do Farol num MR

## Contexto

O Farol apontou um P1 (`broken-auth`) no `webhook-gitlab`, exposto à internet: o `/webhook` aceitava qualquer requisição se o `GITLAB_SECRET_TOKEN` faltasse, permitindo cards falsos (phishing) em salas do Google Chat. Havia ainda um P2 (comparação do token em tempo não constante) e um P3 (threadKey sem encoding na URL do Chat). O Bolt não abriu correção automática.

## O que fiz

- Antes de mexer, confirmei que o secret está montado em dev e prd e que prd não teve nenhum 401 em 14 dias, ou seja, a correção não quebraria as ~14 mil notificações por semana.
- Extraí o `safeEqual` para um helper comum com validação fail-closed, usado pelo `/webhook`, `/v2/webhook` e `/reminder`; codifiquei o `threadKey`; testes cobrindo sem secret, token inválido e token certo; README e `.env.example` atualizados.

## Resultado

- Os três achados (P1, P2, P3) fecham num MR só, sem impacto esperado em prd.

## Evidências

- Jira: [PRD-181366](https://contabilizeicontabilidade.atlassian.net/browse/PRD-181366)
- MR: https://gitlab.com/ctbz/experts/atendimento-canais/webhook-gitlab/-/merge_requests/23
- Nota: [[seguranca-token-webhook]]
