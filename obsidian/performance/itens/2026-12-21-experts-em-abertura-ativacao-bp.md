---
name: 2026-12-21-experts-em-abertura-ativacao-bp
description: "Bot de WhatsApp mandava cliente Experts em abertura para a IA de Ativação BP desde 24/10 (~485 tickets); causa achada no dialogue builder da Ultimate, correção v11, teste E2E em prd e virada no mesmo dia"
metadata:
  type: project
tags:
  - performance
titulo: "Experts em abertura caindo na IA de Ativação BP: causa, correção e E2E em prd no mesmo dia (PRC-157804)"
data: 2026-12-21
periodo: 2026QD3
categorias: [qualidade, incidente]
impacto: alto
fontes: ["[[PRC-157804 - Cliente Experts em abertura cai no grupo AIDA Ativação BP]]", "[[PRD-184004]]", "[[PRD-184005]]"]
---

# Experts em abertura caindo na IA de Ativação BP (PRC-157804)

- **Período:** 2026QD3 · **Categorias:** qualidade, incidente · **Impacto:** alto

## Contexto

Desde 24/10/2026, cliente Experts com empresa ativa em abertura (SOCI não finalizado) que escolhia "Falar com minha Assessoria" no WhatsApp era derrubado pelo bot `[prod] ctbz wpp main` na IA de Ativação BP. Um gatilho do Zendesk tirava o ticket na hora para Onboarding [Experts], então o problema quase não virava chamado e ficou escondido por ~2 meses.

## O que fiz

- Achei a causa no dialogue builder da Ultimate (pelo Claude in Chrome, lendo a API do dashboard): o `Wpp Shared | Ativacao Inbound` separava Experts x BP pelo `plano` do processo, que a consulta CNPJ do ramo da empresa não preenche.
- Medi o impacto pelo histórico de eventos do Zendesk (BigQuery): ~485 tickets com a assinatura do bug.
- Revisei a v11 criada pelo time (decide também por `possuiAcessoExperts`) e achei um ramo do `COUNT_BUSINESS_HOUR_TAGS` que pulava a condição nova, corrigido antes do teste.
- Destravei o teste em prd: rota de escrita do impersonate do `bots-api` no Kong (kong-config !748, com permissão só para o consumidor do Bruno) e E2E pelo WhatsApp Web com evidências no Jira.
- Documentei ACR (PRD-184004), defeito (PRD-184005) e o playbook, e mapeei as demais PRCs do board (nenhuma outra com a mesma causa).

## Resultado

- Ticket de teste 30805027 caiu em AIDA [Ativação] [WhatsApp] [Experts] em vez do BP; ponteiro liberado para todos em 2026-12-21, PRC e defeito fechados no mesmo dia.
- Fim do desvio de ~10 a 25 tickets por dia útil para a fila errada (a conferir em 24–48 h).

## Evidências

- Playbook: [[PRC-157804 - Cliente Experts em abertura cai no grupo AIDA Ativação BP]]
- Jira: PRC-157804, ACR PRD-184004, defeito PRD-184005, E2E PRD-184009
- MR: kong-config !748
