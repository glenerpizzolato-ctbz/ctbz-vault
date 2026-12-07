---
name: 2026-12-07-api-pendencias-cliente
description: "API das 22 pendências do cliente por ticket para os Avisos Críticos do Dados do Cliente, juntando Painel do Assessor e Central de Rotinas, em 4 MRs encadeados, e correção da contagem do botão"
metadata:
  type: project
tags:
  - performance
titulo: "API de pendências do cliente por ticket (Painel do Assessor + Central de Rotinas)"
data: 2026-12-07
periodo: 2026QD3
categorias: [entrega, ia, qualidade]
impacto: alto
fontes: ["[[PRD-180705]]", "[[plano-pendencias-cliente]]", "[[fontes-dados-cliente]]"]
---

# API de pendências do cliente por ticket

## Contexto

O épico PRD-164630 leva para dentro do ticket do Zendesk as pendências do cliente que hoje ficam espalhadas entre o Painel do Assessor (alertas de relacionamento) e a Central de Rotinas (pendências operacionais). O PRD-180705 é a API no `atendimento-zendesk`, com 23 critérios de aceite.

## O que fiz

- Plano em artefato com a origem de cada uma das 22 pendências e as diferenças entre o plano e o pedido da relatora ([[plano-pendencias-cliente]]).
- Validei na cópia do Painel (que lê a matriz de prod) a regra do detrator em dois ciclos: só "DETRATOR RECORRENTE" vale (2.729 clientes), o "DETRATOR 1X" (10.021) é só uma das duas notas.
- Implementação com IA (Claude Code) em 4 MRs encadeados (!298 a !301): catálogo em tabela editável sem deploy, cliente da Central que expõe o status HTTP (o 205 virava "sem pendência"), 14 regras da Central e 8 do Painel, montagem com sobreposições e a rota por ticket com 401/403/404/422/429/503 e telemetria sem CNPJ. Critérios de aceite viraram testes, 100% de branches.
- Corrigi o botão Avisos Críticos, que contava chaves e rotinas fora do catálogo, tratava o 205 como zero, só contava o Painel para Experts e contava o detrator 1X como dois ciclos: agora conta pela mesma lista.

## Resultado

- Uma chamada por ticket devolve a lista pronta para a tela (título, nível, quantidade, totais e estado de cada fonte), com resposta parcial honesta quando uma fonte falha.
- O número do botão passa a bater com a lista que o guardião abre.

## Evidências

- [[PRD-180705]] (decisões e MRs), Jira PRD-180705, MRs !298, !299, !300 e !301 do atendimento-zendesk.
