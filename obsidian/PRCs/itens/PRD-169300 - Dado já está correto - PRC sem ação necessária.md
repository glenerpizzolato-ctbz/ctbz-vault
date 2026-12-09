---
name: prc-sem-acao-necessaria
description: PRC — pedido já atendido ou problema já normalizado quando chega a nós (ex: nome do cliente na Zendesk já atualizado); comentar com evidência, vincular à ACR PRD-169300 e arquivar
metadata:
  type: reference
tags:
  - prc
canal:
  - wpp
dominio:
  - atendimento
sistemas:
  - zendesk
acr:
  - "[[PRD-169300]]"
ocorrencias:
  - PRC-155237
  - PRC-156833
  - PRC-155947
qtd_ocorrencias: 3
ultima_ocorrencia: 2026-12-04
---

# Dado já está correto - PRC sem ação necessária

## Sintoma

O chamado pede um ajuste (ex: trocar o nome do cliente/sócio na Zendesk após alteração contratual, label `eng_canais_dados_zendesk_desatualizados`), mas ao conferir o dado já está correto ou o atendimento do cliente já se normalizou. Nenhuma ação nossa é necessária.

## Como resolver

1. Conferir o dado na fonte (ex: usuário/organização na Zendesk) e tirar um print como evidência.
2. Comentar no PRC explicando que o dado já está correto, com o print embutido no comentário (upload pelo `uploadAttachmentToJiraIssue` fase 1 + `addOrEditJiraIssueComment` com `inlineFileId`).
3. Vincular à ACR **PRD-169300** ("[ACR] PRCs sem problema identificado - atendimento do cliente já normalizado"), link `Problem/Incident` com o PRC *is caused by* PRD-169300 (`createJiraIssueLink` com `inwardIssue: PRD-169300`, `outwardIssue: <PRC>`).
4. Atribuir ao Glener (se o dev preferir `Concluído` em vez de arquivar, ver o fechamento do PRC-156833 abaixo) (no `editJiraIssue`, passar `assignee` como `{"accountId": "..."}`: a string pura voltou sem gravar) e arquivar com a transição `Archived` (201), que sai direto de `Backlog`/`To-do` sem tela.

## Ocorrências

- PRC-155237 (ONCO HEALTH SOLUTIONS LTDA): pedido para trocar o nome na Zendesk para "Igor Andrade de Castro", que já estava assim.
- PRC-156833 (GT RICCARDI ATIVIDADE MEDICA LTDA, 68308199000153): Zendesk não achava a GT na busca de solicitante ao abrir ticket (mesmo e-mail da cliente na GABRIELLA TOMAZ RICCARDI LTDA, parecia o caso do [[PRD-151519 - Contato na Zendesk com nome de ex-sócio ou dados de outra empresa do cliente]]). Quando fomos testar, o ticket novo já abria com a solicitante vinculada à organização da GT: comentado com o print pedindo para a relatora tentar de novo e fechado como `Concluído` a pedido do dev (de `Archived`: `To-do` 211 → `Started` 61 → `Solved` 121), com N3 Expert - Projetos `31450`, Devido `22182`, Funcionalidade Atendimento - Usuários `32047`, Grau Alto - Impactou Operação `20700`, Ofensor `zendesk_dados_desatualizados`, Resolução Envio de orientações (devido) `18253`, Tipo Suporte a operação `18048`. Vale testar a abertura do ticket antes de investigar usuários/organizações.
- PRC-155947 (ALBERTO FREDERICO PENNA CHAVES DA ROCHA & CIA LTDA, label `eng_canais_cadastro_contato`): pedido para cadastrar o telefone da sócia no Zendesk porque o bot do WhatsApp a rejeitava como usuária não cadastrada. Quando chegou a nós o telefone já estava vinculado à empresa na plataforma (skill `find-companies-by-phone`) e ela já tinha sido atendida pelo WhatsApp (ticket de 30/11 em `tickets` do atendimento-zendesk, por `requester_phone` exato e `organization_cnpj`). Para "usuário não cadastrado" no bot, a fonte é a plataforma (telefone do sócio/responsável), não o usuário da Zendesk: conferir as duas antes de agir. Fechado como `Concluído` a pedido do dev (`Started` 61 → `Solved` 121, com Funcionalidade Atendimento - WhatsApp `28568`, Ofensor `cadastro_zendesk` e os demais campos iguais aos do PRC-156833); a `Solved` aceitou os campos direto na transição.
