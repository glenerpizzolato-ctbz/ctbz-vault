---
name: plataforma-crm-web-indice
description: "Índice de notas do repositório plataforma-crm-web: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - plataforma-crm-web
repositorio: plataforma-crm-web
caminho: ~/repositories/plataforma-crm-web
---

# plataforma-crm-web

Repositório em `~/repositories/plataforma-crm-web`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[api-gateway-bots-whatsapp]] (em `apis/`) — rotas `dados-cliente/buscar-por-telefone` e `buscar-por-telefone-e-cnpj` chamadas pelo bot via gateway, como obter a `x-api-key` e o estado da collection `docs/bruno`
- [[build-e-testes-local]] — o código está no GitLab (`ctbz/atendimento/geral`), não no Bitbucket do origin; libs Maven internas pelo registry do GitLab (Artifactory 403); como rodar testes e ktlint
- [[dependencias-plataforma-crm-web|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[historico-mrs-plataforma-crm-web|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
