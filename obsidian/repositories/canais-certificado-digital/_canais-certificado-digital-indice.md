---
name: canais-certificado-digital-indice
description: "Índice de notas do repositório canais-certificado-digital: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - canais-certificado-digital
repositorio: canais-certificado-digital
caminho: ~/repositories/canais-certificado-digital
---

# canais-certificado-digital

Repositório em `~/repositories/canais-certificado-digital`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[visao-geral-canais-certificado-digital]] — o que é (serviço de CD do concierge no WhatsApp), rotas, quem chama (canais-adk e o navegador do cliente pelo Webview), fontes (monolito e contabilizei-certificados), estado no Firestore, eventos, onde roda e flags
- [[rodar-e-testar-canais-certificado-digital]] — pnpm 12 com token do registry, testes/typecheck/lint/arch (747 testes ok), dev local, coleção Bruno em `api/` com assinatura HMAC e o cenário de teste da empresa 12996446000105
- [[dependencias-canais-certificado-digital|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[alertas-canais-certificado-digital|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
