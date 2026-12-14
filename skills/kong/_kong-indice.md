---
name: kong-indice
description: "Índice das skills do domínio Kong (kong-config): testes de rotas e permissões por consumer no API gateway"
metadata:
  type: reference
tags:
  - skills-indice
  - kong
---

# Kong

Skills do API gateway (Kong, repositório `kong-config`).

## Testes (`tests/`)

- [test-kong-consumer-permissions](tests/test-kong-consumer-permissions/SKILL.md) — regressão das permissões por consumer de um serviço (padrão bots-api): sondas ativas por rota (401/403/serviço/catch-all) e tráfego real de todos os consumers no log do Kong contra o YAML do origin/master (previsto-403, catch-all, upstream_uri), com relatório para evidência no Jira
