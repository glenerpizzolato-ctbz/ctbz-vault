---
name: prc-email-zendesk-principal-digitado-errado-550
description: PRC — cliente não recebe as respostas do ticket porque o e-mail principal do perfil no Zendesk está digitado errado (550 5.1.1 user_does_not_exist) e o certo ficou como secundário; a sincronização da plataforma manda o e-mail certo mas não troca o principal; tornar o certo principal
metadata:
  type: reference
tags:
  - prc
canal:
  - email
dominio:
  - atendimento
sistemas:
  - zendesk
  - plataforma-back-worker
acr:
  - PRD-151519
ocorrencias:
  - PRC-158351
qtd_ocorrencias: 1
ultima_ocorrencia: 2026-12-22
---

# Cliente não recebe e-mail do Zendesk: e-mail principal digitado errado (550 5.1.1)

> [!info] Diferença para os casos parecidos
> Aqui há **rejeição 550 5.1.1** (`user_does_not_exist`). Com 552, veja [[PRD-165493 - Cliente não recebe e-mail - caixa do destinatário cheia (552)]]; sem nenhuma falha, veja [[PRD-165493 - Cliente não recebe e-mail do Zendesk sem falha de entrega (spam ou CC com e-mail digitado errado)]].

## Sintoma

- O CS informa um e-mail correto no chamado, mas o cliente não recebe as respostas do ticket. O ticket tem a tag `system_email_notification_failure`.
- Os e-mails automáticos (guias, agrupamento), que saem pelo email-service com o e-mail da plataforma, são enviados normalmente ao endereço certo.

## Causa

- O e-mail **principal** do usuário no Zendesk tem erro de digitação, e o certo está só como identidade **secundária**. O Zendesk notifica apenas o principal.
- A sincronização da plataforma ([[sincronizacao-usuario-zendesk]]) envia o e-mail certo no `PUT` do usuário e responde sucesso, mas o principal continua errado. Por isso não se corrige sozinho.

## Como confirmar (só leitura)

1. `GET /api/v2/email_notifications?filter[ticket_id]=<ticket>` (com `Accept: application/json`): `user_does_not_exist` / `550 5.1.1` no solicitante. Comparar o endereço letra a letra com o do chamado.
2. `GET /api/v2/users/<id>/identities.json`: qual e-mail está com `primary: true`. O `deliverable_state` pode dizer `deliverable` mesmo com as rejeições; não confiar nele.
3. Logs da sincronização (`contabilizeiapp`): o JSON do "Iniciando atualização do usuário Zendesk" mostra o e-mail da plataforma. Se estiver errado lá também, corrigir a plataforma antes.

## O que fazer

1. Com aprovação: `PUT /api/v2/users/<id>/identities/<id da identidade certa>/make_primary.json`.
2. Conferir as identidades. Remover a errada é opcional e só depois de a certa ser a principal.
3. O CS reenvia com uma nova resposta pública; as mensagens rejeitadas não são reenviadas sozinhas. Conferir `none` na `email_notifications`.
4. Vincular à ACR PRD-151519 (`inwardIssue` = ACR, `outwardIssue` = PRC) e fechar com os campos de [[PRD-151519 - Cliente com mais de um contato cadastrado com mesmo telefone na zendesk]], ajustando o ofensor para `zendesk_dados_desatualizados`. De `Backlog`: preencher antes `customfield_43868` = `{"id":"69249","child":{"id":"69250"}}` (Macrotema e Microtema), depois `Em Andamento` (231) → `Solved` (121).

## Ocorrências

- PRC-158351 (2026-12-22, LL PUBLICIDADE E DESIGN, ticket 30792690): principal `ric***@gmail.com` sem uma letra do nome desde 01/2022, certo como secundário desde 04/2022; 4 de 4 notificações ao principal rejeitadas, e também as dos tickets 30049276 e 29895118 (10/2026). Corrigido em 23/12/2026 com o `make_primary` (HTTP 200) e fechado como devido; o reenvio ficou com o CS, sem entrega conferida até o fechamento.

## ACR para vincular

[PRD-151519](https://contabilizeicontabilidade.atlassian.net/browse/PRD-151519): Desincronização de Dados de Contato: Atualização de E-mail do Responsável.
