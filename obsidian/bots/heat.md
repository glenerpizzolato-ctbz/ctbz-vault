---
name: heat
description: "Heat: plataforma de gestão visual de projetos e portfólio da CTBZ (time Plataforma IA) em processos.ctbz.com.br/heat - estratégia (drivers e OKRs), discovery (árvore de oportunidades, Matriz CSD), WBS e roadmap com sincronização com o Jira, agentes de IA e MCP próprio"
metadata:
  type: reference
tags:
  - bots
  - heat
  - ia
---

# Heat

Não é um bot de conversa: é a plataforma de **gestão visual de projetos e portfólio** do time Plataforma IA (squad `inteligencia-artificial-processos`, `apps/heat` no monorepo `sdlc/processos` e repo `sdlc/heat`), com agentes de IA embutidos e um MCP. Endereço: https://processos.ctbz.com.br/heat/ (abre em `/heat/estrategia`; a raiz `processos.ctbz.com.br/` dá 404, cada app tem seu caminho, como `/bolt`).

## O que tem

- **Estratégia** (`/heat/estrategia`, abas Acompanhamento e Planejamento): os 9 drivers da empresa (Excelência na Experiência, Core e Expansão, Ecossistema, Reforma Tributária, Eficiência, Segurança e Compliance, Cultura, Governança Ágil, AI-First), OKRs com indicador realizado x meta por semana, projetos em execução e discoveries em estudo, e "Exportar slides" (pranchas 16:9).
- **Discovery**: árvore de oportunidades (Opportunity Solution Tree) e Matriz CSD (certezas, suposições e dúvidas), com evidências do BigQuery e agentes de IA (Vertex AI) que ajudam a preencher a matriz.
- **Projetos**: gate de governança (não avança de fase sem métrica North Star, ou dispensa justificada), **WBS** hierárquica (histórias tipo CL-01…) projetada no **roadmap** com marcos (sprints, trimestres, releases) e histórico de status.
- **Sincronização com o Jira**: Plan → Review → Push/Pull, com estado sombra (shadow state) para ver e resolver divergências antes de escrever no Jira.
- **Workspaces** multitenant com papéis `viewer` < `member` < `admin` < `owner`.
- Relatos de defeito feitos pela interface do Heat entram na esteira do [[bolt]].

## Acesso pelo Claude

MCP `claude.ai Heat` (`https://processos.ctbz.com.br/mcp/heat`), conector da organização: autenticar pelo `/mcp`. No mesmo host há o `claude.ai Plataforma IA` (`/mcp/ia-processos`). Há ainda o script `scripts/obsidian-heat-sync` no GitLab do time.

## Exemplo de uso

O projeto "Importação em Lote CSA" (Billing) teve o WBS (31 histórias) montado no Heat e comparado com a especificação de solução em https://outline.ctbz.com.br/doc/heat-wbs-CaiBziGNg6; o acompanhamento seguiu nos cards do épico no Jira.

Fontes: base de conhecimento (processos `gestao-de-workspaces-e-portfolio-heat`, `gestao-de-portfolio-csd-e-wbs`, `roadmap-e-gestao-de-portfolio`) e a tela do Heat, lidas em 30/11/2026.
