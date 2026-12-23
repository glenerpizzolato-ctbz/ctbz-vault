---
name: survey-service-indice
description: "Índice de notas do repositório survey-service: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - survey-service
repositorio: survey-service
caminho: ~/repositories/survey-service
---

# survey-service

Repositório em `~/repositories/survey-service` (GitLab `ctbz/experts/atendimento-canais/survey-service`, branch padrão `master`). Envia o CSAT desde a virada de 11/11/2026 (antes era o experts-service) e o NPS. Notas sobre ele, uma linha por nota.

- [[hooks-e-registry-survey-service]] — pre-commit/pre-push (typecheck, lint, suíte inteira) exigem Node 26 e token do registry privado; como rodar sem mexer no `.npmrc`
- Runbook da virada do CSAT: `docs/runbook/cutover-csat-prd.md` (checklist numerado e contínuo entre fases; a conferência do opt-out da blocklist saiu no MR !30, PRD-182047). O bloqueio de pesquisa é o opt-out `SURVEY` do contato-service, não a `blocklist` do experts-service: ver [[optout-survey-blocklist-csat]].
- [[historico-mrs-survey-service|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[alertas-survey-service|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
