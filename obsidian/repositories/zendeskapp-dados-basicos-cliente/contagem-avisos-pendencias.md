---
name: contagem-avisos-pendencias
description: "Como o app Dados do Cliente calcula o número de \"Avisos e Pendências (N)\": pendências + mensagens das duas abas + Minucioso e Complexidade (1 cada), e por que mensagens e especificidades carregam na abertura"
metadata:
  type: project
tags:
  - zendeskapp-dados-basicos-cliente
  - avisos-pendencias
atualizado_em: 2026-12-10
---

# Contagem de Avisos e Pendências

Regra (pedido de 10/12/2026, MR !21, commit `83c9852`): o título "Avisos e Pendências (N)", na Tela 1 e na Tela 2, soma pendências + mensagens para o cliente + mensagens para o atendente + Minucioso (conta 1 se tiver algum item) + Complexidade (conta 1 se tiver algum item). Antes, era só o número de pendências.

- Cálculo em `src/app/modules/AvisosPendencias/contagemAvisos.ts` (`contarAvisos`).
- Para o número estar pronto na Tela 1, mensagens (duas chamadas, uma por aba) e especificidades passaram a ser chamadas **na abertura do app**, junto com as pendências. Antes eram preguiçosas (só ao abrir a Tela 2 ou a busca): são 3 chamadas a mais por abertura de ticket.
- Sem número enquanto as pendências não chegam (ou falham) ou enquanto qualquer outra fonte carrega: nunca um total que não veio da API nem um número que pula.
- Fonte com erro fica fora da soma; o erro aparece no bloco dela na Tela 2.
- Evidências (local com ZAF falso e Zendesk de dev): `~/Downloads/tests/e2e-contagem-avisos/`, também no comentário da sub-task E2E [PRD-182190](https://contabilizeicontabilidade.atlassian.net/browse/PRD-182190) (card PRD-182188).
