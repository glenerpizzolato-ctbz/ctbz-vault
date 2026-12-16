---
name: 2026-12-15-inativo-telefone-internacional-e2e
description: "Correção do fluxo de inativos com telefone internacional na Ultimate validada ponta a ponta em prd via WhatsApp Web automatizado, com massa controlada no banco, tickets sem CSAT e um bug antigo de loop achado no Count"
metadata:
  type: project
tags:
  - performance
titulo: "Inativo com telefone internacional: correção validada e2e em prd e bug de loop no Count achado"
data: 2026-12-15
periodo: 2026QD3
categorias: [qualidade, ia, entrega]
impacto: medio
fontes: ["[[inativos-telefone-internacional-testes]]", "[[inativos-telefone-internacional]]", "[[testar-bot-whatsapp]]", "[[documentar-teste-a-teste]]"]
---

# Inativo com telefone internacional: validação e2e em prd

## Contexto

Clientes de empresa inativa que falam de telefone internacional recebiam "Seu plano atual não possui atendimento via WhatsApp" em vez do fluxo de inativos (PRD-182915, alerta do bots-api).

## O que fiz

- Ajustei os replies Id Empresa Auth v04 e Cliente Inativo v06 na Ultimate, isolados por ponteiro só para os telefones de teste.
- Validei em prd com o Claude in Chrome conversando no WhatsApp Web. A massa foi trocada por transação no `flags_telefone_internacional`, com commit/rollback conferido. Cada ticket foi fechado com tags anti-CSAT e `ticket_teste`, e cada cenário foi documentado antes do próximo (padrão novo no vault).
- Recriei o end-user de teste no Zendesk e atualizei a skill de limpeza de tickets.

## Resultado

- 7 cenários rodados (A1 a A6 e B8): 6 passaram. Os 3 motivos de inatividade e o caso de 2+ empresas caem no menu certo, sem pedir CNPJ duas vezes. Nenhum CSAT foi disparado.
- O A5 achou um bug que já existia em prd: a ação de incremento do Count grava uma key truncada (`tryInputCnpjPhoneInternat`), e o cliente internacional com 2+ empresas que erra o CNPJ fica em loop. A correção é de 1 campo.

## Evidências

- PRD-182922 (comentários por cenário), PRD-182915, notas [[inativos-telefone-internacional-testes]] e [[inativos-telefone-internacional]].
