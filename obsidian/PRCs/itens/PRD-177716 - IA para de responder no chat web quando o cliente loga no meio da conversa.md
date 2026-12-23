---
name: prc-chat-ia-para-de-responder-troca-usuario
description: PRC — no chat web o solicitante muda de "Web User" para o cliente no meio do atendimento e a IA (aida-back) para de responder; as mensagens passam a chegar pela conversa antiga do usuário logado e são descartadas ("nao agendada (ticket inativo)")
metadata:
  type: reference
tags:
  - prc
canal:
  - chat
dominio:
  - atendimento
sistemas:
  - contabilizei-crm-widget-window
  - zendesk
  - aida-back
acr:
  - PRD-177716
ocorrencias:
  - PRC-158420
qtd_ocorrencias: 1
ultima_ocorrencia: 2026-12-23
---

# IA para de responder no chat web quando o cliente loga no meio da conversa

## Sintoma

- O ticket (`via` Mensagens, assunto "Conversa com Web User <id>") troca de solicitante: de "Web User <id>" para o nome do cliente.
- No Zendesk o cliente continua escrevendo; na tela da AIDA as últimas mensagens não aparecem, e não há resposta nem transferência.

## Causa

1. **Origem (widget)**: o chat começa sem login, numa conversa anônima do Sunshine. Ver [[autenticacao-chat-web-zendesk]].
2. Quando o login entra (ex: o cliente reabre o chat), o Zendesk junta o anônimo ao usuário real. As mensagens novas ficam no mesmo ticket, mas chegam pela **conversa antiga** do usuário logado.
3. **Descarte (aida-back)**: `handle_new_message` (`services/zendesk/zendesk_service.py`) acha o ticket só pelo `conversationId` (`find_by_conversation_id`). A conversa antiga aponta para um ticket anterior já fechado, e a mensagem é salva mas não processada.

## Como confirmar

1. `tickets` (`prd_crm_atendimento_zendesk`): assunto com "Web User", solicitante com o nome do cliente; guardar o `sunshine_conversation_id` e o do ticket de chat anterior do mesmo `requester_id`.
2. Logs do `aida-prd`, na janela da troca: `"<conversa antiga>" AND "nao agendada"`. O `controle_id` é o ticket antigo, com `status=Fechado`.
3. Logs do `contabilizei-prod-01`: `AuthController - assinando token` segundos antes da troca.
4. O log do `aida-classifier-prd-api` traz a mensagem crua, com `authenticated` (False → True) e o `userAgent` (desktop x mobile).

## Correções

- **Widget** ([PRD-177716](https://contabilizeicontabilidade.atlassian.net/browse/PRD-177716), MR !5 do `contabilizei-crm-widget-window`): só abre o chat depois do login. Em prd desde 02/12/2026. Não cobre o `ChatZendeskMobile` e, após 5 falhas, abre sem login. O caso de 15/12 (desktop) aconteceu depois dela; motivo não provado.
- **aida-back** ([PRD-179917](https://contabilizeicontabilidade.atlassian.net/browse/PRD-179917), squad IA - Atendimento): é onde a mensagem se perde. Em backlog em 23/12/2026, sem correção. Medição registrada no card em 28/11/2026: 32 tickets em 30 dias, 107 em 180.

## Como encaminhar

Comentar a causa com as evidências, vincular à ACR PRD-177716 (`Problem/Incident`, `inwardIssue` = ACR), relacionar ao PRD-179917 (`Relates`) e trocar o Assigned Squad para `IA - Atendimento` (`39241`), sem mudar o status.

## Ocorrências

- PRC-158420 (ticket 30709265, 2026-12-15): conversa anônima `6b213ddac2d3d2569d430aba`; login às 10:32:26 (Brasília), solicitante trocado às 10:32:31; o "Sim" das 10:32:48 chegou pela `6b0f04a7e86e0c19a80a3081`, ligada ao ticket 30524803 (fechado). 9 mensagens descartadas até 15:05. Gerou reclamação na ouvidoria (ticket 30722538, REC-16731). Transferido para o squad IA - Atendimento em 23/12/2026.
