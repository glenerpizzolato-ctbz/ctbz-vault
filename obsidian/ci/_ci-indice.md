---
name: ci-indice
description: "Índice de armadilhas e diagnósticos de pipeline (GitLab CI) e do quality gate do Sonar"
metadata:
  type: reference
tags:
  - ci-indice
---

# CI e Sonar

Armadilhas e diagnósticos de pipeline e do quality gate do Sonar: por que o gate caiu e como resolver.

- [[sonar-duplicacao-codigo-novo|Sonar: duplicação em código novo]] — gate de 6% em código novo: diagnosticar pelo MCP (`search_duplicated_files`), mexer em arquivo antigo o torna código novo, literais não quebram duplicação; extrair o idêntico para um service comum
- [[pipeline-repo-novo-sem-variaveis-ci|Repo novo sem variáveis de CI]] — pipeline sem build/lint/test e Sonar do MR com cobertura 0%; copiar as variáveis de um repo do mesmo tipo
- [[sonar-cobertura-branches-kotlin|Sonar: cobertura de branches em Kotlin]] — gate de 90% de branches no código novo; safe calls, let/takeIf e lambdas inline geram ramos inalcançáveis; diagnosticar com jacoco.xml × git diff e trocar por orEmpty/!!
- [[sonar-cobertura-excluida-no-runner|Sonar: 0% em código testado]] — `new_coverage` 0.0 com teste existente: o arquivo está nas exclusões de cobertura do runner (vitest/jest/jacoco) e não entra no relatório importado pelo Sonar
- [[pnpm-401-branch-atras-do-bump-de-versao|pnpm: 401 no lint/test]] — lint e test-vitest com ERR_PNPM_FETCH_401 e "Lockfile failed supply-chain policy check" quando a branch ficou atrás do bump automático de versão da master; rebasear sobre a master
- [[sonar-excecoes-e-mr-encadeado|Sonar: MR encadeado e exceções por arquivo]] — corrente de MRs analisada contra a master (herda as violações do MR de base; rebasear e cancelar a pipeline antiga); `sonar.issue.ignore.multicriteria` por regra e arquivo para regra sem correção
- [[sonar-new-violations-todo-portugues|Sonar: new_violations e o "Todo" em português]] — gate com limite 0 cai até por issue INFO; "Todo" em comentário vira S1135, ternário aninhado vira S3358, complexidade > 15 vira S3776; diagnosticar pelo MCP com a chave do PR do log; sem VPN, pelo `sonar` CLI (`sonar api get …`); S2699 em teste vitest só com `.not.toHaveBeenCalled()`
- [[sonar-repo-novo-sem-analise-da-branch-padrao]] — repo novo: sonar-merge-request falha com "No branch exists in Sonarqube with the name main" até a master ser analisada uma vez
- [[ctbz-check-sonar-vitest]] — ctbz-check-test falha e pula build/lint/test: vitest.config literal (sem mergeConfig) e sonar-project.properties com projectName, tests, test.inclusions; como rodar o checker local
- [[cache-dependencias-compartilhado-entre-branches|Cache de dependências compartilhado]] — test-vitest com "Failed to resolve import" do pacote recém-adicionado: o cache `dependencies-protected` tem uma chave só para todas as branches e pipelines simultâneas (corrente de MRs) o sobrescrevem; rodar a pipeline do MR de novo, uma de cada vez
- [[vitest-desempenho-no-ci|Vitest lento no CI]] — onde vai o tempo (junit × duração do job), pod com 4 CPUs disputadas, projeto node em vmThreads ~5× mais rápido (exceções: Blob entre realms, timers), reporter verbose estoura o log de 4 MB, semgrep varre os *.test.ts
- [[job-de-migration-com-pnpm-install|Job de migration quebrando no pnpm install]] — `packages field missing`, EACCES ao recriar node_modules ou "Failed to switch pnpm" no before_script: a imagem node:22 tem pnpm 9 e o job não deve instalar (usa o node_modules do cache); a variável vem do repo devops pipeline (`custom/<grupo>/<repo>.yml`) e o sync sobrescreve ajuste manual
- [[terraform-prd-invalid-jwt-signature]] — `terraform init` de prd com `invalid_grant: Invalid JWT Signature`: chave nova do Vault ainda não propagou; retry depois de 1–2 min
