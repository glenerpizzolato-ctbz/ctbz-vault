---
name: jira-trocar-tipo-do-card
description: Como trocar o tipo de um card PRD pelo MCP (campo "Tipo de item", não "issuetype") e a automação que reatribui o card ao SVC - Bolt na troca
metadata:
  type: reference
tags: [jira, fluxo-de-trabalho]
---

# Trocar o tipo de um card PRD pelo MCP do Atlassian

- `editJiraIssue` com `{"name": "issuetype", ...}` falha com "Field issuetype is not editable". Usar o nome em português: `[{"name": "Tipo de item", "value": {"name": "Melhoria do produto"}}]`. Funciona no card pai (sub-tasks, épico, Quarter e Assigned Squad continuam).
- **Armadilha**: ao trocar o tipo, uma automação reatribui o card ao `SVC - Bolt`. Logo depois, devolver o responsável (`assignee: {"id": "<accountId do usuário>"}`) e conferir com `getJiraIssue`. Visto em 2026-12-11 no PRD-182439 (Demanda Técnica → Melhoria do produto).
