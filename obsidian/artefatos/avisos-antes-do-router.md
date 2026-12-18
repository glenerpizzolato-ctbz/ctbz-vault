---
name: avisos-antes-do-router
description: "Artefato Avisos antes do router: onde ficam hoje as mensagens de aviso do bot de WhatsApp (só no Menu Inic Experts) e o plano para movê-las para antes do Journey router, com público TODOS/BP/EXPERTS no bots-api e no experts-admin"
metadata:
  type: reference
tags:
  - artefatos
  - ultimate
  - bots-api
  - experts-admin
  - avisos-chatbot
link: https://claude.ai/artifact/EZpLW3iAW4eEMYAr55H3qn
arquivo: arquivos/avisos-antes-do-router.html
slug_artefato: 6ddbc673-aa50-4266-acfc-68951c38d655
criado_em: 2026-12-18
atualizado_em: 2026-12-18
retrato: "bots-api origin/master a491584, experts-admin local 3079b99, notas do vault do bot main (Menu Inic v56, Journey router v09); dialogue builder não relido"
---

# Avisos antes do router

Link: https://claude.ai/artifact/EZpLW3iAW4eEMYAr55H3qn · HTML: [arquivos/avisos-antes-do-router.html](arquivos/avisos-antes-do-router.html)

## O que mostra

- Fluxo hoje x proposto (SVG): hoje o aviso só existe no `Wpp Exp | Menu Inic v56`; BP vai direto para a AIDA e nunca vê, e Experts que cai numa IA sem passar pelo Menu Inic também não.
- Proposta: nó `check-warning-message` no início de um Journey router v10, passando `bp={{possuiAcessoBasicoPadraoMultibeneficios}}` e `experts={{possuiAcessoExperts}}`; Menu Inic perde o nó (senão duplica).
- Back (bots-api): coluna `publico` (TODOS/BP/EXPERTS), filtro em memória sobre o cache diário, sem parâmetros = comportamento atual, conflito de janela só quando os públicos se cruzam.
- Admin (experts-admin, AvisosChatbot): campo obrigatório de público + badge.
- Decisões para o PO, riscos e ordem de entrega (back → admin → canário na Ultimate → virada junto com o Menu Inic).

## Conclusão principal

Mover o nó sem separar por público faz o BP passar a ver avisos pensados para Experts; por isso back e admin vão antes da Ultimate.

## Quando atualizar

Quando o PO decidir as perguntas em aberto, quando os MRs forem abertos ou quando o dialogue builder for relido (caminhos Experts que pulam o router).

## Relacionadas

- [[avisos-chatbot-bots-api]] · [[menu-inic-experts-ramificacoes]] · [[testes-roteamento-bp-n1-n2]]
