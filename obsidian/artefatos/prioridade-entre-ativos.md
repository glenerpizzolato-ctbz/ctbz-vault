---
name: prioridade-entre-ativos
description: "Artefato com as propostas para o conflito de dois ativos válidos no WhatsApp (CSAT x aviso de guias): linha do tempo do caso, validação da ideia de endpoint + regra na Ultimate e cinco caminhos comparados, com a recomendada (prioridade no backend)"
metadata:
  type: reference
tags:
  - artefatos
  - csat
  - whatsapp-ativo
  - agrupamento-guias
  - ultimate
link: https://claude.ai/artifact/SGiYu8Sty6fQQjz2EL7Qfy
arquivo: arquivos/prioridade-entre-ativos.html
slug_artefato: cca63aa8-851a-4ef0-bd29-6287ecc15e10
criado_em: 2026-12-18
atualizado_em: 2026-12-18
retrato: "versão 1797620914-6a2c · atendimento-zendesk origin/HEAD e ultimate-as-a-code docs/flows/prd/mensagem-ativa.md em 18/12/2026 · números da ACR PRD-183160"
---

# Prioridade entre ativos (CSAT x guias)

Link: https://claude.ai/artifact/SGiYu8Sty6fQQjz2EL7Qfy · cópia: [arquivos/prioridade-entre-ativos.html](arquivos/prioridade-entre-ativos.html)

> Recomendação substituída por [[ajuste-csat-x-guias]] em 22/12/2026 (sem mudar envio nem backend).

## O que mostra

- Linha do tempo do ticket 30704467 (CSAT 24h sobreposto à guia 72h, resposta capturada pelo CSAT) e os números da ACR (401 / 129 / 39).
- Validação da ideia inicial (endpoint para contar ativos + "exatos 2, CSAT e JUMP" na Ultimate + PATCH no CSAT).
- Cinco propostas com alcance, esforço e risco: A ideia sem endpoint novo, B prioridade no backend (recomendada), C flag no envio (da ACR), D mais recente vence, E casar pela mensagem respondida (quoted message x `idMessageBroker`, não verificado).

## Conclusão

- O endpoint novo é redundante: `GET bots/whatsapp/mensagem/ativa?fluxo=ESPECIAIS` já devolve todos os ativos habilitados e válidos com `categoria`/`template`, por `criado_em DESC`.
- O PATCH grava `RESPONDIDA` e publica comentário privado: não serve para descartar o CSAT; precisa de status próprio (ex: `SUPERADA`).
- JUMP não é só guia: a regra precisa olhar o template.
- Recomendada: mapa de prioridade no `atendimento-zendesk` (ordena o GET e desabilita os perdedores no PATCH do vencedor) e a Ultimate seguir o índice 0.

## Quando atualizar

Quando a demanda "[ultimate] Prioridade do agrupamento sobre CSAT" decidir a proposta ou mudar o fluxo `Outbound Especiais` / a rota de mensagem ativa.

## Relacionadas

- [[csat-x-ativo-de-guia]] (ACR PRD-183160)
- [[mapa-whatsapp-ativo]]
