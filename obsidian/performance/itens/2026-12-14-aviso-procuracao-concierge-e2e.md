---
name: 2026-12-14-aviso-procuracao-concierge-e2e
description: "Aviso de procuração a vencer no Concierge (PRD-179479) entregue em dev com o roteiro E2E T1–T17 completo e uma correção de confiabilidade achada no teste (segunda leitura da procuração)"
metadata:
  type: project
tags:
  - performance
titulo: "Aviso de procuração a vencer no Concierge: entrega validada E2E em dev e correção de confiabilidade"
data: 2026-12-14
periodo: 2026QD3
categorias: [entrega, qualidade, ia]
impacto: alto
fontes: ["[[PRD-179479]]", "[[rodar-e-testar-canais-adk]]"]
---

# Aviso de procuração a vencer no Concierge

## Contexto

971 empresas Experts com a procuração do e-CAC vencida ou vencendo em até 60 dias, 949 delas no pico de 28/12/2026, com entrega exigida até 15/12. O Concierge (IA do WhatsApp) passa a avisar uma vez, oferecer a assessoria e marcar toda transferência com nota e tag (PRD-179479).

## O que fiz

- Corrigi a pipeline do MR (quality gate do Sonar), liguei a flag em dev pelo repositório `pipeline` (MR !3928) e redeployei.
- Conduzi com agentes de IA o roteiro E2E T1–T17 inteiro, local e no `canais-adk-dev`, incluindo os cenários que dependem do zendesk-agents (transferência pendente e retorno do ativo de guias simulados com a mesma mensagem e estado), e achei massa de dev para cada um (empresa na janela, vencida, fora, sem data, com guia em atraso).
- O teste revelou que a elegibilidade do experts-nfs chega a 2 s sem cache, estoura o teto de 1,5 s do prefetch e deixa a conversa sem aviso; implementei uma segunda leitura no turno seguinte (commit `7e17773`) e comprovei em dev forçando a falta de cache.

## Resultado

- T1–T17 executados em dev: 16 passaram por completo; T16 ok no aviso (a parte de guias depende de dado do aida-back de dev) e T17 adaptado (validade vem do experts-nfs, payload do bots-api sem `dadosAcesso`).
- Correção de confiabilidade antes da produção: 1 de 39 leituras em dev ficava sem aviso; com a segunda leitura, o caso reproduzido passou a avisar.
- Evidências completas (transcrições, logs e eventos) anexadas no card de testes.

## Evidências

- Jira: PRD-179479 (PRD), PRD-182726 (desenvolvimento), PRD-182727 (testes E2E, 3 comentários e anexos de 14/12/2026).
- MRs: canais-adk !257, pipeline !3928.
- Vault: [[rodar-e-testar-canais-adk]].
