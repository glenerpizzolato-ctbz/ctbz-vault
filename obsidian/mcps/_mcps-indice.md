---
name: mcps-indice
description: "Índice dos MCPs e ferramentas de IA internas da CTBZ usadas com o Claude (Vibecoding, Flow Design, Flow SDD) e onde ficam os demais conectores"
metadata:
  type: reference
tags:
  - mcps-indice
---

# MCPs

MCPs e ferramentas de IA internas da Contabilizei. Os conectores da organização (`claude.ai …`) já vêm cadastrados no Claude Code e só pedem autenticação: `/mcp` → escolher o servidor → Authenticate com a conta Google da empresa (`claude mcp list` mostra quem está "Needs authentication").

- [[vibecoding|Vibecoding]] — criar e publicar apps internos conectados a Jira, GitLab, Sentry, BigQuery e planilhas, sem programar; também publica no HTML Share
- [[flow-design|Flow Design]] (em `design-system/`) — leva uma tela até o código com os componentes do Design System e entrega como MR; não atende React para navegador
- [[flow-sdd|Flow (SDD)]] — CLI de spec-driven development (refine → plan → build); usado pelo time e abandonado

Outros conectores internos do time Plataforma IA: Heat (`processos.ctbz.com.br/mcp/heat`, ver [[heat]]), Plataforma IA (`/mcp/ia-processos`) e Guia Engenharia (`guia-engenharia.prd.ctbz.com.br/guia/mcp`). Jira e Confluence: Atlassian Rovo (`mcp.atlassian.com`, ver [[rovo]]). Bots: [[_bots-indice|Bots]].
