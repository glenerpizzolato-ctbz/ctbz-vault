---
name: pipeline-tempo-atendimento-canais-admin
description: "atendimento-canais-admin: onde vai o tempo da pipeline (test-vitest 11–16 min no caminho crítico) e o que foi medido para acelerar (node em vmThreads: suíte −14 a −32%)"
metadata:
  type: reference
tags:
  - atendimento-canais-admin
  - ci
---

# Tempo da pipeline

Linha de base (15–16/12/2026): MR ~15–18 min, master ~21–26 min. Caminho crítico: `build` (1–3 min) → `test-vitest` (11–16 min, era ~7 em jul/2026) → `sonar-merge-request` (~1 min; `sonar` na master 5–7 min) → release. `semgrep-sast` (6–13 min) roda em paralelo e vira o próximo gargalo do MR.

- A config da pipeline do repo fica no `pipeline`, em `custom/ctbz/experts/atendimento-canais/atendimento-canais-admin.yml`; o `.gitlab-ci.yml` daqui só inclui o componente.
- Medido local (4 CPUs): suíte atual 304 s; com o projeto `node` em `vmThreads` e 3 arquivos num projeto `node-threads` (`useExportNotasPdf.test.ts`, `comunicacao-incidente.service.test.ts`, `whatsapp-custos.servico.test.ts`), 208 s no Node 22 e 590 × 685 s no Node 26, com coverage igual. Detalhes gerais em [[vitest-desempenho-no-ci]].
- Um teste chega a tentar ler o Firestore real (`access-control-store`) com as credenciais locais; no CI cai em ENOENT do `gcloud-api-key.json` e segue com o baseline.
- Plano e evidências: oportunidade "Aumentar velocidade pipe atendimento-canais-admin" no BahCode.
