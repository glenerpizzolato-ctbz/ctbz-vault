---
name: mapa-concierge-copilot
description: "Artefato Mapa do Concierge e Copilot: qual plano é atendido por qual sistema (Concierge Experts no canais-adk x AIDA no aida-back), qual copilot o assessor recebe, os três sentidos de Concierge, repositórios, como conversam (diagrama), telas de gestão, flags e resultado dos testes"
metadata:
  type: reference
tags:
  - artefatos
  - concierge
  - copilot
  - canais-adk
  - zendesk-agents
  - aida-back
link: https://claude.ai/artifact/WxWFT6pBfTQbvC9HV1vvHn
arquivo: arquivos/mapa-concierge-copilot.html
slug_artefato: f298f433-8a05-4520-b353-351cceeb0909
criado_em: 2026-12-14
atualizado_em: 2026-12-14
retrato: "versão 1797275412-1ed8 · código conferido na master de 14/12/2026: canais-adk 75b6601, zendesk-agents 6322301, aida-back 04406c225, zendeskapp-concierge 0cec23e, atendimento-zendesk 8b73d268b, experts-nfs 4663a20b, bots-api 54fff17, canais-certificado-digital 948a1aa"
---

# Mapa do Concierge e Copilot

Link: https://claude.ai/artifact/WxWFT6pBfTQbvC9HV1vvHn (privado; compartilhar pela página). Fonte: [arquivos/mapa-concierge-copilot.html](arquivos/mapa-concierge-copilot.html) (Hallmark, tema Ultraviolet).

## O que mostra

- Diagrama de rotas: cliente → Ultimate → grupo do Zendesk → zendesk-agents/canais-adk (Experts, em roxo) ou aida-back (BP), e o assessor vendo sugestões e ações no app pelo Firestore do CRM.
- Tabela plano × quem atende × copilot × copilot actions × regra no código.
- Os três sentidos de "Concierge", repositórios e onde rodam, o fluxo em oito passos, telas de gestão, flags e o resultado das suítes de teste.

## Conclusão principal

BP (Básico, Padrão, Avançado) e Multibenefícios são atendidos e têm copilot no **aida-back**; Experts com `allow_concierge_experts` cai no **Concierge Experts** do canais-adk e o copilot do assessor Experts é o agente `copilot` do canais-adk (`canais_adk_mode`). O copilot actions não depende de plano: liga por atendente (`ai_flag.actions`).

## Quando atualizar

Quando mudar o roteamento da Ultimate, os grupos mapeados no zendesk-agents, o `strategy_picker` do aida-back, as telas de gestão ou o rollout das flags. Republicar com o slug acima e atualizar `atualizado_em` e `retrato`.

## Relacionadas

[[ecossistema-concierge]] · [[planos-e-funcionalidades]] · [[rodar-e-testar-ecossistema-concierge]] · [[_concierge-indice]]
