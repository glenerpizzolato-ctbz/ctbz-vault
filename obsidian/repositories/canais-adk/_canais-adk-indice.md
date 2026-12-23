---
name: canais-adk-indice
description: "Índice de notas do repositório canais-adk: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - canais-adk
repositorio: canais-adk
caminho: ~/repositories/canais-adk
---

# canais-adk

Repositório em `~/repositories/canais-adk`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[visao-geral-canais-adk|Visão geral]] — o que é, onde roda (Cloud Run `canais-adk-dev`/`-prd` em atendimento-canais), rotas da API, como zendesk-agents e aida-back chamam, sessão, envelopes, infra e interruptores
- [[agentes-canais-adk|Agentes]] — concierge_experts e subagentes (NF, NF exterior, CD), copilot, copilot_actions_agent, copilot_consultor, customer_summary, NF v3, massivo e knowledge_book_agent: modelo, tools, hooks, quem chama
- [[planos-e-roteamento-canais-adk|Plano x agente]] — só Experts roda aqui; o copilot do BP fica no aida-back; onde cada decisão mora no código
- [[rodar-e-testar-canais-adk|Rodar e testar]] — pré-requisitos, .env para dev, dev UI, curl, como testar cada fluxo, evals e o resultado real de typecheck, lint e testes (2026-12-14)
- [[armadilhas-canais-adk|Armadilhas]] — env com nome divergente, Concierge sem `ZENDESK_AGENTS_URL`, globalInstruction do raiz, Pub/Sub de ticket, Bruno legado, divergências com o knowledge book
- [[dependencias-canais-adk|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[historico-mrs-canais-adk|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[alertas-canais-adk|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
