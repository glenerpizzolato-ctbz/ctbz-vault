---
name: sonar-excecoes-e-mr-encadeado
description: "Sonar no MR: corrente de MRs analisada contra a branch padrão (herda as violações do MR de base) e como dispensar uma regra sem correção possível num arquivo só pelo sonar-project.properties (issue.ignore.multicriteria)"
metadata:
  type: reference
tags:
  - ci
  - sonar
criado_em: 2026-11-30
---

# Sonar: MR encadeado e exceções por arquivo

## MR encadeado herda as violações do MR de base

O job `sonar-merge-request` roda com `-Dsonar.pullrequest.base=${CI_DEFAULT_BRANCH}`: cada MR é analisado contra a `master`, **não** contra a branch alvo dele. Numa corrente (branch chaining), o MR 2, 3… mostra no gate todas as violações do MR 1 ainda não mergeado. Se o MR 1 recebe correções depois, os seguintes só melhoram depois de rebaseados sobre ele. Visto no zendeskapp-warnings-and-messages !6 a !8 (79 violações herdadas do !5).

Depois do merge do MR de base, o GitLab reaponta o próximo para a `master`, mas não cria pipeline: rebasear sobre a `master`, dar push e cancelar a pipeline antiga que ainda estiver rodando (senão ela pode sobrescrever a análise, ver [[sonar-new-violations-todo-portugues]]).

## Dispensar regra sem correção possível

Para regra que não tem correção no código (diretiva `@theme` do Tailwind v4 no analisador de CSS, primitiva genérica de tabela do shadcn, `execCommand` de editor rico), o `sonar-project.properties` aceita exceção por regra **e** arquivo, que vale no CI (confirmado no zendeskapp-warnings-and-messages !5, gate verde):

```properties
# e1: motivo em uma linha
sonar.issue.ignore.multicriteria=e1
sonar.issue.ignore.multicriteria.e1.ruleKey=css:S4662
sonar.issue.ignore.multicriteria.e1.resourceKey=src/styles/theme.css
```

Manter o escopo num arquivo só, com o motivo no comentário, e isolar o código problemático num módulo próprio (ex: `comandosEditor.ts` só com o `execCommand`) para a exceção não esconder outras ocorrências.
