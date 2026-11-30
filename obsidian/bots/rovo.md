---
name: rovo
description: "Atlassian Rovo na CTBZ: IA do Jira/Confluence (Search, Chat e Agentes). Onde roda sozinho - comentários automáticos em todo PRC novo (relatório de qualidade da abertura e análise com squad sugerida e chamados parecidos), agentes de QA QAdson e Guardião da Qualidade (SbrissIA) nos cards e plano de ação de incidentes - e como usar"
metadata:
  type: reference
tags:
  - bots
  - rovo
  - ia
  - jira
---

# Rovo (Atlassian)

IA da Atlassian embutida no Jira e no Confluence: **Rovo Search** (busca em todas as ferramentas conectadas), **Rovo Chat** (botão "Ask Rovo", escolhendo o agente) e **Agentes Rovo** (persona, cenários e acionadores que rodam sozinhos num evento do Jira). Tem acesso a tudo o que está no Jira, o que o torna bom em contexto de negócio e fraco no técnico (não conhece código nem a documentação do COE). As saídas são curtas.

## Onde roda sozinho

### PRC aberto (visto em 26/11/2026)

Logo depois da criação de um PRC, o "Automation for Jira" publica dois comentários gerados pelo Rovo (ex: PRC-156113):

1. **Relatório de Validação de Qualidade** da abertura, para quem abriu: score (ex: 75%), status (APROVADO ✅ ou não), pontos de atenção por critério (descrição do problema, evidências/anexos, dados técnicos ID/CNPJ, título do chamado) e dicas para melhorar. Feito para a melhoria contínua do Atendimento.
2. **Análise e Recomendações da IA**, para quem vai tratar: squad sugerida (Assigned Squad) com justificativa, chamados semelhantes (PRD/PRC antigos) com a pista de solução, causas comuns, etapas de diagnóstico e soluções já aplicadas.

Usar como ponto de partida e conferir: a análise vem só do histórico do Jira e pode sugerir caminho errado ou genérico. No PRC-156113 o relatório deu "APROVADO" e o time recusou por falta de CNPJ e de identificação da empresa.

### Cards de desenvolvimento (time de Excelência / QA)

Dois agentes criados pelo time de Excelência rodam quando a história sai do detalhamento para **To-do**:

- **QAdson Agent**: revisão de requisitos com foco em qualidade (pontos críticos e ambiguidades, recomendações, checklist para o refinamento, análise INVEST). Sai como comentário no card.
- **Guardião da Qualidade (SbrissIA)**: análise de riscos, plano e cenários de teste. Sai numa sub-task de Estratégia de Testes.

Também dá para chamar no comentário/descrição do card ou pelo Ask Rovo, com pedido direto: "Faça uma análise de riscos do PRD-XXXX e crie a estratégia de testes" (considerando Figma/imagens anexadas, se houver). Card vago gera resposta vaga ou alucinação de regra de mercado.

### Incidentes Críticos e Graves

Ao mover um IP de ABERTO para RESOLVIDO, um agente Rovo sugere a mitigação e a automação cria o card "Plano de Ação - Incidente" com ela na descrição e as sub-tasks de Post Mortem e monitoramento. Ver [[processo-incidentes-ip]].

## Rovo pelo Claude

O conector `claude.ai Atlassian Rovo` (`https://mcp.atlassian.com/v1/mcp/authv2`) é o MCP oficial da Atlassian para Jira e Confluence (autenticar pelo `/mcp`). No Claude Code também há o MCP `atlassian` já em uso para criar e ler cards. O Flow ([[flow-sdd]]) usava o Rovo MCP no `/flow.refine` para ler o ticket.

## Fontes

Outline: "Tutorial ROVO" (https://outline.ctbz.com.br/doc/tutorial-rovo-vi7PS0EBJk), "Atlassian Rovo para Análise de Risco e Estratégia de Teste" (https://outline.ctbz.com.br/doc/atlassian-rovo-para-analise-de-risco-e-estrategia-de-teste-6XjCO1dcXR), "9 - Registro Automatizado do Plano de Ação de Incidentes" (https://outline.ctbz.com.br/doc/9-registro-automatizado-do-plano-de-acao-de-incidentes-2CHONFOtXz) e comentários nos PRCs, lidos em 30/11/2026. Diferente do [[bolt]], o Rovo não abre MR nem mexe em código.
