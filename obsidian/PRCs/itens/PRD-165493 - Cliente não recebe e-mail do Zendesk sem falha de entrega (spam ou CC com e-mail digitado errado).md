---
name: prc-email-zendesk-sem-falha-de-entrega
description: PRC — cliente (e CCs) não recebem as respostas do ticket do Zendesk, mas todas as notificações saíram sem falha de entrega; causa no cadastro dos destinatários (CC com domínio digitado errado, perfil sem e-mail, e-mail fora do CC) ou no spam do cliente; confirmar pelos audits e pela Email Notifications API e fechar como indevido na ACR PRD-165493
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
  - atendimento-zendesk
acr:
  - PRD-165493
ocorrencias:
  - PRC-156467
  - PRC-156326
  - PRC-157667
qtd_ocorrencias: 3
ultima_ocorrencia: 2026-12-15
---

# Cliente não recebe e-mail do Zendesk sem falha de entrega (spam ou CC com e-mail digitado errado)

> [!info] Diferença para os casos parecidos
> Aqui o Zendesk **envia e não recebe nenhuma devolução**. Se houver rejeição 552, veja [[PRD-165493 - Cliente não recebe e-mail - caixa do destinatário cheia (552)]]. Se o solicitante do ticket não tiver e-mail (conversa paralela vinda do WhatsApp), veja [[PRD-180493 - Cliente não recebe e-mail do atendimento - cadastro duplicado no Zendesk (WhatsApp sem e-mail)]].

## Sintoma

- "Cliente não recebe nossos e-mails", com datas que batem com as respostas públicas de um ticket do Zendesk e e-mails "em cópia".
- Os e-mails são as notificações do gatilho "[GUIDE] [CS] - Chamado atualizado (notif cliente)" (id 45242163), com o assunto "Chamado Atualizado (<ticket>) Re: …". Não passam por Mandrill, HubSpot nem email-service.

## Causa

- O envio funciona; o problema é cadastral no Zendesk ou na caixa do cliente:
  - **CC com domínio digitado errado** (ex: `outllok.com`). Esses domínios de erro de digitação costumam existir e aceitar tudo (MX em `mailerhost.net`), então **não há bounce** e o conteúdo do ticket vai para um terceiro. Conferir com `dig +short MX <domínio>`.
  - CC com perfil sem e-mail (criado pelo WhatsApp): não recebe nada.
  - E-mail citado pelo CS que existe no Zendesk, mas não está no CC do ticket.
  - Solicitante com entrega OK: a mensagem está no lixo eletrônico, na aba "Outros" ou numa regra da caixa.
  - **E-mail citado é identidade secundária do solicitante**: o Zendesk só envia para o e-mail principal do perfil, então o Gmail citado pelo CS nunca recebe. Conferir em `GET /api/v2/users/<id>/identities.json` (principal x secundário) e nos audits de qual e-mail o solicitante responde. Solução: trocar o principal ou pôr o e-mail em CC.
  - Domínio próprio do cliente num provedor de hospedagem (ex: MX `mx.petry.net.br`): o servidor aceita e o antispam/quarentena do provedor retém depois, sem bounce. Conferir o MX com `dig +short MX <domínio>` e orientar o TI do cliente a olhar a quarentena e liberar os remetentes.

## Como confirmar

1. Banco do atendimento-zendesk (prod, só leitura): `SELECT id, created_at, status, via, requester_id, organization_cnpj, group_name, subject, cc_names FROM tickets WHERE id = <ticket> LIMIT 1` e as datas das respostas com `regexp_matches(comments_formatted::text, 'Atualizado por: ([^\n]+)', 'g')`. Busca por `552` em `comments` pode dar falso positivo (pedaço de id).
2. API do Zendesk de prod (só leitura, `user_email` + `personal_user_token_prod` do `.env` de `~/repositories/experts-bruno/zendesk-api`, auth basic `email/token`):
   - `GET /api/v2/tickets/<ticket>/audits.json?include=users`: eventos `Notification` (gatilho e destinatários) e `Cc` de cada comentário público; os `users` trazem o e-mail de cada CC.
   - `GET /api/v2/email_notifications?filter[ticket_id]=<ticket>` (**exige o header `Accept: application/json`**, senão 415): `delivery_status` por destinatário. `none` / "Nenhuma resposta de falha de entrega recebida" = aceito pelo provedor.
   - `GET /api/v2/tickets/<ticket>.json` (`collaborator_ids`, `email_cc_ids`) e `GET /api/v2/users/search.json?query=<email>` para ver se o e-mail citado existe e está no ticket.
3. Comparar os e-mails sem exibi-los inteiros (mascarar a parte local).

## O que fazer

1. Comentar no PRC: quais e-mails são, que todos saíram sem falha, o diagnóstico por destinatário e as orientações ao CS (corrigir o e-mail digitado errado com urgência, ajustar os CCs, reenviar com nova resposta pública) e ao cliente (abaixo).
   - **Comprovação**: anexar ao comentário a resposta JSON da `email_notifications` de cada ticket (sem mascarar: o Jira é interno e o e-mail já está no chamado), mais uma tabela por notificação com data/hora em Brasília, evento (abertura/resposta pública), destinatário e `delivery_status`. É ela que mostra ao solicitante que não houve erro no disparo; exemplos em [Evidência por ocorrência](#Evidência%20por%20ocorrência).
   - Explicar o limite: `none` (código 0) = o servidor do destinatário aceitou, sem recusa nem devolução; uma falha viria com o código (`MAILBOX_FULL` 552, `MAILBOX_UNAVAILABLE` 550, `DOMAIN_NOT_FOUND`, recusa por política/spam). O que acontece depois do aceite (antispam, quarentena, regra da caixa) o Zendesk não enxerga.
2. Vincular a ACR de indevidos: `Problem/Incident` com `inwardIssue` = **PRD-165493** e `outwardIssue` = PRC.
3. Do `To-do`, não há `Solved`: `Started` (61) → atribuir ao Glener (o Started reatribui a quem executou) → `Solved` (121) com os campos de indevido do [[PRD-165493 - Cliente não recebe e-mail - caixa do destinatário cheia (552)|playbook do 552]].

### Orientação ao cliente (repassar pelo CS)

1. **Buscar na caixa**: procurar pelo assunto "Chamado Atualizado (<ticket>)" ou pelo remetente da Contabilizei em **todas as pastas** (Lixo eletrônico/Spam, "Outros"/"Promoções", Arquivo, Lixeira) e conferir se há **regras/filtros** que movem ou apagam mensagens. No Gmail/Workspace, `in:anywhere "Chamado Atualizado"`; no Outlook, pesquisar em "Todas as pastas". Achando, marcar como "não é spam" e adicionar o remetente aos contatos confiáveis.
2. **Verificar com o provedor de e-mail** (o TI da empresa ou o suporte da hospedagem, descoberto pelo MX: `dig +short MX <domínio>`): a mensagem foi **aceita** pelo servidor deles, então o provedor consegue rastreá-la nos logs. Passar a ele, de cada notificação, a **data/hora**, o **destinatário**, o remetente (domínio `contabilizei.com.br` / Zendesk) e o **`message_id`** que vem no JSON (ex: `<N57ZPZGKV2N_…_sprut@zendesk.com>`), pedindo que localizem a mensagem nos logs, na quarentena ou no antispam, liberem as retidas e coloquem os remetentes da Contabilizei na lista de permitidos.
3. Depois da liberação, o CS reenvia com uma nova resposta pública no ticket e confirma com o cliente; até lá, as respostas importantes seguem também pelo WhatsApp.

## Ocorrências

- PRC-156467 (2026-12-09, REINALDO DA SILVA ARAUJO, ticket 30428593 de alteração contratual, empresa 69539109000106; o CNPJ do chamado era outra empresa do casal) — 8 notificações sem falha; CC "Bianca Vieira" com `canal_suporte.chris@outllok.com`; CC "BIANCA VIEIRA | GESTÃO & SAÚDE" sem e-mail; o usuário `biancasouza1992@gmail.com` existia, mas fora do CC. Chamado citava 5 casos e só detalhou um.
- PRC-156326 (2026-12-09, ELOAR PRODUCOES E EVENTOS, tickets 30313027, 30394884 e 30498086, solicitante financeiro@ do domínio próprio) — 6 notificações sem falha, sem CC; MX da hospedagem Petry (`mx.petry.net.br`), DMARC `p=none`. Cliente crítica (ex-detratora); entrada funcionando. Fechado em 09/12/2026 como indevido, com tabela de Message-IDs e JSON da API no comentário e orientação ao TI/provedor para rastrear na quarentena.
- PRC-157667 (2026-12-15, PRIMO SERVICOS DE ENGENHARIA, ticket 30622065, solicitante com e-mail principal `apr***@` de domínio próprio no Google Workspace) — 19 notificações sem falha (`none`), CC `car***@` do mesmo ticket. O Gmail citado (`sal***@gmail.com`) era só identidade secundária; todas as respostas dela vieram do e-mail principal. Fechado em 18/12/2026 como indevido, com tabela de Message-IDs e orientações ao CS (trocar o principal ou pôr em CC) e à cliente.

## Evidência por ocorrência

Resposta da `GET /api/v2/email_notifications?filter[ticket_id]=<ticket>` de cada caso (e-mails mascarados no vault; no comentário do PRC vão inteiros).

### PRC-156467 — ticket 30428593 (21 notificações, todas `none`; os CCs `outllok.com` mostram o domínio digitado errado aceitando sem bounce)

> [!example]- JSON — ticket 30428593
> ```json
> {
>   "email_notifications": [
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32461517052060.json",
>       "notification_id": 32461517052060,
>       "ticket_id": 30428593,
>       "comment_id": 32461517038876,
>       "email_id": "01M9DGA66863H25V52N9K6RS3N",
>       "message_id": "<1D5WJRRG9ND_6b19595f4121f_54458f4add79a9_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-09T13:36:31Z",
>       "updated_at": "2026-12-09T13:36:31Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32459157120028.json",
>       "notification_id": 32459157120028,
>       "ticket_id": 30428593,
>       "comment_id": 32459157119004,
>       "email_id": "01M9DCAJNQQTWWN9F5STZDDKYF",
>       "message_id": "<1D5WJRRG9ND_6b19490910c03_121ea55a275a8a_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-09T12:26:49Z",
>       "updated_at": "2026-12-09T12:26:49Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32459167077148.json",
>       "notification_id": 32459167077148,
>       "ticket_id": 30428593,
>       "comment_id": 32459157119004,
>       "email_id": "01M9DCAJQAV29GT3PQ8NNFVDN3",
>       "message_id": "<1D5WJRRG9ND_6b1949091d293_cd6fb103aa9bdc_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 32128330504476,
>           "email_address": "can***@outllok.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-09T12:26:49Z",
>       "updated_at": "2026-12-09T12:26:49Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32459167077148.json",
>       "notification_id": 32459167077148,
>       "ticket_id": 30428593,
>       "comment_id": 32459157119004,
>       "email_id": "01M9DCAJQNZP1GS5WET3JGRKE8",
>       "message_id": "<1D5WJRRG9ND_6b1949092b5e1_583f493abf5c44_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-09T12:26:49Z",
>       "updated_at": "2026-12-09T12:26:49Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32404116682396.json",
>       "notification_id": 32404116682396,
>       "ticket_id": 30428593,
>       "comment_id": 32404116681244,
>       "email_id": "01M98D3S1KTNBFGR94HS6GNHCR",
>       "message_id": "<1D5WJRRG9ND_6b16bce77f897_f40fdd8448d983_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-07T14:04:23Z",
>       "updated_at": "2026-12-07T14:04:23Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32404101940380.json",
>       "notification_id": 32404101940380,
>       "ticket_id": 30428593,
>       "comment_id": 32404116681244,
>       "email_id": "01M98D3S2Q96RSSVMSV54PY8PE",
>       "message_id": "<1D5WJRRG9ND_6b16bce794bd9_199bc1030ad2bb_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 32128330504476,
>           "email_address": "can***@outllok.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-07T14:04:23Z",
>       "updated_at": "2026-12-07T14:04:23Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32404101940380.json",
>       "notification_id": 32404101940380,
>       "ticket_id": 30428593,
>       "comment_id": 32404116681244,
>       "email_id": "01M98D3S31W8C678TJW4C9VP6Q",
>       "message_id": "<1D5WJRRG9ND_6b16bce796415_cdb35971381643_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-07T14:04:23Z",
>       "updated_at": "2026-12-07T14:04:23Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32320282849564.json",
>       "notification_id": 32320282849564,
>       "ticket_id": 30428593,
>       "comment_id": 32320282827676,
>       "email_id": "01M8YBKRP0AZAQ1BDTRT81KET3",
>       "message_id": "<1D5WJRRG9ND_6b11980963294_e1c10f4166c139_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-03T16:25:45Z",
>       "updated_at": "2026-12-03T16:25:45Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32258849455516.json",
>       "notification_id": 32258849455516,
>       "ticket_id": 30428593,
>       "comment_id": 32258849433116,
>       "email_id": "01M8S86BMTYNQTTJKDZNS515H0",
>       "message_id": "<1D5WJRRG9ND_6b0efaaceeedd_e27d177207c5e8_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-01T16:49:49Z",
>       "updated_at": "2026-12-01T16:49:49Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32255969356956.json",
>       "notification_id": 32255969356956,
>       "ticket_id": 30428593,
>       "comment_id": 32255969356572,
>       "email_id": "01M8S36PE6ZD4EHGGJ7GHBXR0B",
>       "message_id": "<1D5WJRRG9ND_6b0ee63c37c4e_8a88926e36030c_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-01T15:22:36Z",
>       "updated_at": "2026-12-01T15:22:36Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32255908186524.json",
>       "notification_id": 32255908186524,
>       "ticket_id": 30428593,
>       "comment_id": 32255969356572,
>       "email_id": "01M8S36PF6CHE6SY6G30J1K4XJ",
>       "message_id": "<1D5WJRRG9ND_6b0ee63c345e5_cd44cf51f3f54a_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 32128330504476,
>           "email_address": "can***@outllok.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-01T15:22:36Z",
>       "updated_at": "2026-12-01T15:22:36Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32255908186524.json",
>       "notification_id": 32255908186524,
>       "ticket_id": 30428593,
>       "comment_id": 32255969356572,
>       "email_id": "01M8S36PFHF4165SW47SZBCVJD",
>       "message_id": "<1D5WJRRG9ND_6b0ee63c3282e_f453e26cad3e20_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-12-01T15:22:36Z",
>       "updated_at": "2026-12-01T15:22:36Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32230089109660.json",
>       "notification_id": 32230089109660,
>       "ticket_id": 30428593,
>       "comment_id": 32230089095452,
>       "email_id": "01M8PXQFQ2AQA9H0ZP4TTKV4AR",
>       "message_id": "<1D5WJRRG9ND_6b0dc9ab3e63c_8de9e0f53337b1_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-30T19:08:27Z",
>       "updated_at": "2026-11-30T19:08:27Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32230089096988.json",
>       "notification_id": 32230089096988,
>       "ticket_id": 30428593,
>       "comment_id": 32230089095452,
>       "email_id": "01M8PXQFNHWDVAZP4909PJQ3ZM",
>       "message_id": "<1D5WJRRG9ND_6b0dc9ab4820b_92398d3a14648a_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-30T19:08:27Z",
>       "updated_at": "2026-11-30T19:08:27Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32230089109660.json",
>       "notification_id": 32230089109660,
>       "ticket_id": 30428593,
>       "comment_id": 32230089095452,
>       "email_id": "01M8PXQFPPEVGK0CZ5K2BZSFCC",
>       "message_id": "<1D5WJRRG9ND_6b0dc9ab3ca1a_fb50d43fa04125_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 32128330504476,
>           "email_address": "can***@outllok.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-30T19:08:27Z",
>       "updated_at": "2026-11-30T19:08:27Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32162103700252.json",
>       "notification_id": 32162103700252,
>       "ticket_id": 30428593,
>       "comment_id": 32162103667228,
>       "email_id": "01M8EZK0QQWTK0D0CPDDQE8Y7X",
>       "message_id": "<1D5WJRRG9ND_6b09b8b521f91_7929ac2c722083_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 32128330504476,
>           "email_address": "can***@outllok.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-27T17:07:01Z",
>       "updated_at": "2026-11-27T17:07:01Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32162103700252.json",
>       "notification_id": 32162103700252,
>       "ticket_id": 30428593,
>       "comment_id": 32162103667228,
>       "email_id": "01M8EZK0R3XNGYGV5792PWPZMZ",
>       "message_id": "<1D5WJRRG9ND_6b09b8b52a47d_26b3026d8685b4_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 30821301316636,
>           "email_address": "rua***@contabilizei.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-27T17:07:01Z",
>       "updated_at": "2026-11-27T17:07:01Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32162103668380.json",
>       "notification_id": 32162103668380,
>       "ticket_id": 30428593,
>       "comment_id": 32162103667228,
>       "email_id": "01M8EZK0N7QK7D3GTA1223W81S",
>       "message_id": "<1D5WJRRG9ND_6b09b8b51e595_aec8f709b4016b_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-27T17:07:01Z",
>       "updated_at": "2026-11-27T17:07:01Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32129599871900.json",
>       "notification_id": 32129599871900,
>       "ticket_id": 30428593,
>       "comment_id": 32129599871516,
>       "email_id": "01M8C4DKFKES447RZ01HYVJ0NZ",
>       "message_id": "<1D5WJRRG9ND_6b08434792117_72a45dc52a87aa_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-26T14:33:43Z",
>       "updated_at": "2026-11-26T14:33:43Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32129599891740.json",
>       "notification_id": 32129599891740,
>       "ticket_id": 30428593,
>       "comment_id": 32129599871516,
>       "email_id": "01M8C4DKGFSW42CS7QTV84ZQ4P",
>       "message_id": "<1D5WJRRG9ND_6b08434795fcc_d6e0a27aeb8d51_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 32128330504476,
>           "email_address": "can***@outllok.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-26T14:33:43Z",
>       "updated_at": "2026-11-26T14:33:43Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32076736098076.json",
>       "notification_id": 32076736098076,
>       "ticket_id": 30428593,
>       "comment_id": 32076736097948,
>       "email_id": "01M87DDA99RQ1ZWE6SARWANJDS",
>       "message_id": "<1D5WJRRG9ND_6b05d8bf11437_4ff9d709d09074_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 26356595300380,
>           "email_address": "rar***@outlook.com",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-24T18:34:39Z",
>       "updated_at": "2026-11-24T18:34:39Z"
>     }
>   ],
>   "next_page": null,
>   "previous_page": null,
>   "count": 21
> }
> ```

### PRC-156326 — tickets 30313027, 30394884 e 30498086 (6 notificações para o solicitante, todas `none`)

> [!example]- JSON — ticket 30313027
> ```json
> {
>   "email_notifications": [
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/31809609656988.json",
>       "notification_id": 31809609656988,
>       "ticket_id": 30313027,
>       "comment_id": 31809609654812,
>       "email_id": "01M7BAQBCFCQRZNVY3RNH66MNA",
>       "message_id": "<RV7ZKN0Z943_6af777ba1a16c_7d310d3960c727_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 25273407266332,
>           "email_address": "fin***@eloareventos.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-13T20:48:58Z",
>       "updated_at": "2026-11-13T20:48:58Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/31808570819612.json",
>       "notification_id": 31808570819612,
>       "ticket_id": 30313027,
>       "comment_id": 31808570817820,
>       "email_id": "01M7B7BNQ1GQHT08PFG7A8JJST",
>       "message_id": "<RV7ZKN0Z943_6af769f189bd9_d2d87ae077b62d_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 25273407266332,
>           "email_address": "fin***@eloareventos.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-13T19:50:09Z",
>       "updated_at": "2026-11-13T19:50:09Z"
>     }
>   ],
>   "next_page": null,
>   "previous_page": null,
>   "count": 2
> }
> ```

> [!example]- JSON — ticket 30394884
> ```json
> {
>   "email_notifications": [
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32035497030300.json",
>       "notification_id": 32035497030300,
>       "ticket_id": 30394884,
>       "comment_id": 32035497028764,
>       "email_id": "01M845BFE9Y7VKFB8WBX2QB82X",
>       "message_id": "<K5P55RWGY7V_6b042e86c8203_2be47f8c85454f_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 25273407266332,
>           "email_address": "fin***@eloareventos.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-23T12:16:07Z",
>       "updated_at": "2026-11-23T12:16:07Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/31979352835996.json",
>       "notification_id": 31979352835996,
>       "ticket_id": 30394884,
>       "comment_id": 31979352831132,
>       "email_id": "01M7WCYK66CQMTYMD8PGJ83GEV",
>       "message_id": "<K5P55RWGY7V_6b00351256a6e_de33c757f6a77a_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 25273407266332,
>           "email_address": "fin***@eloareventos.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-20T11:54:58Z",
>       "updated_at": "2026-11-20T11:54:58Z"
>     }
>   ],
>   "next_page": null,
>   "previous_page": null,
>   "count": 2
> }
> ```

> [!example]- JSON — ticket 30498086
> ```json
> {
>   "email_notifications": [
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32227009603740.json",
>       "notification_id": 32227009603740,
>       "ticket_id": 30498086,
>       "comment_id": 32227009601820,
>       "email_id": "01M8PPFYF9BYHPPPK1FG48FF3T",
>       "message_id": "<N57ZPZGKV2N_6b0dac07434fe_4f39bbee76cd89_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 25273407266332,
>           "email_address": "fin***@eloareventos.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-30T17:01:59Z",
>       "updated_at": "2026-11-30T17:01:59Z"
>     },
>     {
>       "url": "https://contabilizei.zendesk.com/api/v2/email_notifications/32226435420188.json",
>       "notification_id": 32226435420188,
>       "ticket_id": 30498086,
>       "comment_id": 32226435415196,
>       "email_id": "01M8PND0CNN7A82Z7PMYQ76PWZ",
>       "message_id": "<N57ZPZGKV2N_6b0da78e38478_c6a3210180ce19_sprut@zendesk.com>",
>       "recipients": [
>         {
>           "user_id": 25273407266332,
>           "email_address": "fin***@eloareventos.com.br",
>           "delivery_status": {
>             "id": 0,
>             "name": "none",
>             "code": "0",
>             "message": "Nenhuma resposta de falha de entrega recebida."
>           }
>         }
>       ],
>       "created_at": "2026-11-30T16:42:54Z",
>       "updated_at": "2026-11-30T16:42:54Z"
>     }
>   ],
>   "next_page": null,
>   "previous_page": null,
>   "count": 2
> }
> ```

