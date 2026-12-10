---
name: jira-campo-envolvimento-e2e
description: "Campo Envolvimento da sub-task de e2e no Jira (projeto PRD): o nome tem dois-pontos (\"Envolvimento:\"), id customfield_21691, cascata Testes (29212) -> E2E (29218)"
metadata:
  type: reference
tags:
  - fluxo-de-trabalho
  - jira
---

# Campo Envolvimento da sub-task de e2e (Jira PRD)

- Na sub-task `Qualidade e Testes` (id `19208`) do projeto PRD, o campo "Envolvimento" se chama **`Envolvimento:`** (com dois-pontos) e o id é **`customfield_21691`**.
- É cascata: pai `Testes` (id `29212`), filho `E2E` (id `29218`).
- No `createJiraIssue` do MCP do Atlassian, passar `"Envolvimento:": "Testes / E2E"` (ou `"customfield_21691": {"id": "29212", "child": {"id": "29218"}}`). Com `"Envolvimento"` sem os dois-pontos a criação falha com `INVALID_FIELD_VALUE` ("Field not found").
- Conferido em 2026-12-10 na PRD-182149.
