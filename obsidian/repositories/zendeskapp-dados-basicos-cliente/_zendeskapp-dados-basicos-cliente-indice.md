---
name: zendeskapp-dados-basicos-cliente-indice
description: "Índice de notas do repositório zendeskapp-dados-basicos-cliente: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - zendeskapp-dados-basicos-cliente
repositorio: zendeskapp-dados-basicos-cliente
caminho: ~/repositories/zendeskapp-dados-basicos-cliente
---

# zendeskapp-dados-basicos-cliente

Repositório em `~/repositories/zendeskapp-dados-basicos-cliente`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[dependencias-zendeskapp-dados-basicos-cliente|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[estado-do-app-e-mr-14]] — código vivo no GitLab (Vite + TS) x clone local do Bitbucket antigo; layout novo só no MR !14 (base da área de Avisos e Pendências); rotas e Kong que o app alcança
- [[commit-com-pnpm-11]] — pre-commit quebra com o pnpm 11 (lockfile v6): `pnpm_config_verify_deps_before_run=false`, limpar `pnpm-workspace.yaml`, corpo do commit até 100 colunas
- [[e2e-local-com-zaf-falso]]: rodar o app no Vite local com ZAF client falso no Playwright para simular respostas das rotas
- [[pendencias-incompletas-central-rotinas]] (no atendimento-zendesk) — a nota "Algumas pendências podem não aparecer" vem da Central de Rotinas: frequente em dev, rara em prd
- [[contagem-avisos-pendencias]] — regra do número de "Avisos e Pendências (N)" (pendências + mensagens + Minucioso + Complexidade) e carga na abertura do app
- [[plano-front-avisos-pendencias]] (artefato) — plano do front de Avisos e Pendências (PRD-180706)
- [[historico-mrs-zendeskapp-dados-basicos-cliente|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
