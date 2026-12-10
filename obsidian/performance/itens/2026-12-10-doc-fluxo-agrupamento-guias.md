---
name: 2026-12-10-doc-fluxo-agrupamento-guias
description: "Documentação do fluxo completo do microsservico-agrupamento-guias numa página (artefato), conferida no código, no gatilho do monolito e em prod, com correção do que estava desatualizado"
metadata:
  type: project
tags:
  - performance
titulo: "Documentação do fluxo completo do agrupamento de guias"
data: 2026-12-10
periodo: 2026QD3
categorias:
  - lideranca
  - processo
impacto: medio
fontes:
  - "[[fluxo-microsservico-agrupamento-guias]]"
  - "[[gatilho-agrupamento-e-sem-guia]]"
  - "[[envio-empresas-agrupamento-guias]]"
---

# Documentação do fluxo completo do agrupamento de guias

- **Período:** 2026QD3 · **Categorias:** liderança, processo · **Impacto:** médio

## Contexto

O `microsservico-agrupamento-guias` só tinha um `.drawio` no repositório, desatualizado (crons do `impostos-scheduler`, Mandrill/Twilio, rotas antigas), e o conhecimento estava espalhado em notas por assunto. Quem investiga um PRC de "cliente não recebeu as guias" precisava remontar o fluxo do zero.

## O que fiz

Montei uma página única com o fluxo do cron do dia 15 até o callback: diagrama, calendário das crons, regras de seleção de guias e parcelas, efetivação e PDF, efeito de cada evento no grupo, status, diagnóstico, roteamento da notificação, callbacks, retry, rotas e armadilhas. Conferi cada regra no código da master, achei o gatilho real (cron do App Engine no `plataforma-app-config`, 3 lotes do faturamento-worker) e validei com os números de prod.

## Resultado

- Correção de um dado errado no vault: o BP Simples não ganha grupo (não há cron para o lote), confirmado em prod (nenhum grupo BP + Simples em 202610).
- Dois comportamentos pouco visíveis documentados: `AGRUPAMENTO_SEM_GUIA` não volta com evento de guia, e os consumers dão ack mesmo com falha.
- Retrato de 202610: 31.493 grupos, 72% em `SUCESSO_AGRUPAMENTO`, e-mail com 99,9% de sucesso e WhatsApp com 83%.

## Evidências

- Artefato: https://claude.ai/artifact/6TkJ23hHb6AfkvDTbyPPHL ([[fluxo-microsservico-agrupamento-guias]])
- [[gatilho-agrupamento-e-sem-guia]], [[envio-empresas-agrupamento-guias]]
