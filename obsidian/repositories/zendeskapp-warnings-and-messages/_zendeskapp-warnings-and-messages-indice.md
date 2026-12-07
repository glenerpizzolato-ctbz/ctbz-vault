---
name: zendeskapp-warnings-and-messages-indice
description: "Índice de notas do repositório zendeskapp-warnings-and-messages: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - zendeskapp-warnings-and-messages
repositorio: zendeskapp-warnings-and-messages
caminho: ~/repositories/zendeskapp-warnings-and-messages
---

# zendeskapp-warnings-and-messages

Repositório em `~/repositories/zendeskapp-warnings-and-messages`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[stack-e-execucao-local]] — stack (Node 26, Vite 8, TS 7, Biome, Vitest, Sentinela), rodar fora do Zendesk (client ZAF falso) e dentro (zcli), armadilhas
- [[dependencias-zendeskapp-warnings-and-messages]] — o que consome (atendimento-zendesk, sentinela-foundations, ZAF) e quem consome
- [[historico-mrs-zendeskapp-warnings-and-messages|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[instalacao-e-grupos]] — instalação no Zendesk por ambiente (app_id prd 1321150, dev 1321165) e os grupos de permissão Leitor e Editor/Publicador com os ids
- [[plano-testes-e2e]] — plano de testes E2E da base (PRD-179547): pipelines dev/prd, permissões por grupo, chamada autenticada pelo Kong, e os pré-requisitos que faltavam
- [[plano-testes-e2e-telas]] — plano E2E das telas (PRD-180244): local com API falsa, testes automatizados, dev pelo Chrome e prd só se precisar; blocos A-H, execução de 30/11 (DT1-DT4, Certificadora) e armadilhas de testar dentro do iframe do Zendesk
- [[telas-e-design-system]] — telas de lista e cadastro sobre o DS Sentinela (Tailwind com escalas zeradas, shadcn/Radix do admin), API falsa do pnpm dev e dos testes, lacunas da API, armadilhas e a conferência contra o DS de 2026-11-30
- [[avisos-mensagens-alcance-x-exibicao]] (no atendimento-zendesk) — por que a contagem de alcance é parcial e como a regra é aplicada na exibição
- [[avisos-mensagens-cache-frio-grupos-guardioes]] (no atendimento-zendesk) — erro só na primeira entrada ao carregar grupos e guardiões: cache frio no back acima do limite de ~30s do proxy do ZAF
- [[zendeskapp-warnings-and-messages-architecture|Aplicativo Zendesk - Mensagens e Avisos - Front ADR]] — artefato de arquitetura do app; fonte versionada em docs/architecture.html (ADR-001)
