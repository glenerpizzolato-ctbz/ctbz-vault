---
name: 2026-12-14-mapeamento-ecossistema-concierge
description: "Mapeamento validado no código do ecossistema Concierge/Copilot (8 repositórios, ~16,5 mil testes rodados), base de conhecimento no vault e artefato de planos x sistemas, com 4 achados de segurança"
metadata:
  type: project
tags:
  - performance
titulo: "Mapeamento do ecossistema Concierge e Copilot com validação no código e achados de segurança"
data: 2026-12-14
periodo: 2026QD3
categorias: [lideranca, seguranca, ia]
impacto: medio
fontes: ["[[ecossistema-concierge]]", "[[planos-e-funcionalidades]]", "[[rodar-e-testar-ecossistema-concierge]]", "[[mapa-concierge-copilot]]"]
---

# Mapeamento do ecossistema Concierge e Copilot

## Contexto

O ecossistema Concierge/Copilot (triagem por IA no WhatsApp para Experts, AIDA do BP, copilot e copilot actions do assessor) espalha-se por 8+ repositórios e não tinha documentação consolidada; o knowledge book do time divergia do código em vários pontos. Insumo para o PRD-179479 (aviso de procuração a vencer).

## O que fiz

- Conduzi, com agentes de IA em paralelo, o levantamento de canais-adk, zendesk-agents (incluindo o copilot actions, que criei em 11/2025), aida-back, aida-front, zendeskapp-concierge, atendimento-zendesk, experts-nfs, bots-api e canais-certificado-digital, validando no código da master e rodando as suítes.
- Documentei no vault: pasta `concierge/` (mapa, planos × funcionalidades, rodar e testar), notas por repositório e as dependências nos dois sentidos; publiquei o artefato [[mapa-concierge-copilot]].
- Apontei as divergências do knowledge book e da proposta técnica em relação ao código.

## Resultado

- Respostas objetivas que não existiam escritas: BP usa o aida-back, Experts com flag usa o canais-adk, copilot actions depende do atendente e não do plano, e onde fica cada tela de gestão.
- Suítes rodadas: canais-adk 4.406, zendesk-agents 2.781, aida-back 3.131 (concierge), zendeskapp-concierge 1.664, experts-nfs 3.125, canais-certificado-digital 747, bots-api 347, atendimento-zendesk 132; achados 2 suítes de integração defasadas (canais-adk e zendesk-agents) fora do CI.
- Achados de segurança (não corrigidos, registrados em [[ecossistema-concierge]]): proxy `ALL experts-nfs/*` aberto no BFF com guard que não confere a assinatura do JWT; app que loga o JWT e faz `postMessage(..., '*')`; token literal versionado no Bruno do canais-adk; nome de segredo divergente em dev.

## Evidências

[[ecossistema-concierge]] · [[planos-e-funcionalidades]] · [[rodar-e-testar-ecossistema-concierge]] · [[copilot-actions]] · [[mapa-concierge-copilot]] · PRD-179479
