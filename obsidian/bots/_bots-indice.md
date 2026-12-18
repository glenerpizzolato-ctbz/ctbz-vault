---
name: bots-indice
description: "Índice dos bots e plataformas automáticas internas da CTBZ (Bolt, Heat, Rovo, Sherlock)"
metadata:
  type: reference
tags:
  - bots-indice
---

# Bots

Bots e plataformas automáticas internas da Contabilizei (não os bots de atendimento ao cliente, que ficam em `ultimate/`). Bolt e Heat são do time Plataforma IA (`processos.ctbz.com.br`); o Rovo é a IA da Atlassian dentro do Jira.

- [[bolt|Bolt]] — corrige sozinho Defeitos, ACRs e Demandas Técnicas do PRD e PRCs abertos pelo @Bolt no Chat, abrindo MR para revisão; painel, quando não abre MR e como tratar a MR
- [[rovo|Rovo]] — IA da Atlassian no Jira: comenta sozinho todo PRC novo (relatório de qualidade da abertura e análise com squad sugerida e chamados parecidos), agentes de QA nos cards (QAdson, Guardião da Qualidade) e plano de ação de incidentes
- [[heat|Heat]] — gestão visual de projetos e portfólio: estratégia e OKRs, discovery (CSD), WBS e roadmap sincronizados com o Jira, com MCP próprio
- [[sherlock|Sherlock]] — investigador do Banking no Chat (@Sherlock) para Antifraude: CNPJ + período (até 7 dias) + motivo viram laudo de 11 seções (PDF/Word) sobre transação não reconhecida; acesso restrito

MCPs internos (Vibecoding, Flow Design, Flow): [[_mcps-indice|MCPs]].
