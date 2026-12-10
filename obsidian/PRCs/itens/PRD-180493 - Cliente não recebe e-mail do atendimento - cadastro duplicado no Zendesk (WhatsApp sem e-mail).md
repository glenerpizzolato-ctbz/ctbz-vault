---
name: prc-email-atendimento-cadastro-duplicado-zendesk
description: PRC — cliente não recebe as respostas do atendimento por e-mail porque a conversa paralela foi aberta a partir do WhatsApp e herdou o perfil do Zendesk sem e-mail (cadastro duplicado); unificar os perfis, orientar o CS e evidenciar que os envios automáticos do email-service saíram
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
  - email-service
acr:
  - "[[PRD-180493]]"
ocorrencias:
  - PRC-155922
  - PRC-156117
  - PRC-156002
  - PRC-157202
qtd_ocorrencias: 4
ultima_ocorrencia: 2026-12-09
---

# Cliente não recebe e-mail do atendimento — cadastro duplicado no Zendesk (WhatsApp sem e-mail)

> [!info] Diferença para os casos parecidos
> Aqui não há rejeição nem bounce: o e-mail **nunca é gerado**, porque o solicitante do ticket não tem e-mail. Se o Zendesk mostra rejeição 552, veja [[PRD-165493 - Cliente não recebe e-mail - caixa do destinatário cheia (552)]].

## Sintoma

- "Cliente não recebe nenhum e-mail, nem no spam", com o e-mail cadastrado correto. O atendente diz que "enviou um e-mail" (na verdade, uma resposta pública num ticket).
- O cliente costuma ser atendido pelo WhatsApp, e o ticket em questão nasceu de uma **conversa paralela** (ex: "Nota Fiscal - <empresa> - <CNPJ>").

## Causa

- O cliente tem **dois perfis** no Zendesk: um com o e-mail (formulário, e-mail, web) e outro criado pelo WhatsApp, só com telefone.
- A conversa paralela aberta a partir de um ticket de WhatsApp herda o solicitante do pai, ou seja, o perfil sem e-mail. Esse ticket não é uma conversa de mensagens, então a resposta pública fica só no ticket: não sai por e-mail nem pelo WhatsApp, e o atendente não vê erro.
- Escala medida em 01/12/2026: desde ~05/11, 540 de 6.493 tickets de conversa paralela sem e-mail no solicitante (21 de 133 de NF).

## Como confirmar (prod, só leitura, `bahcode db-query`)

1. Tickets da empresa e o solicitante (o `requester_email` é PII: só dá para compará-lo dentro de `count(*) FILTER`):

```sql
SELECT id, created_at, via, requester_id, group_name, subject,
       count(*) FILTER (WHERE requester_email IS NULL) AS sem_email
FROM tickets WHERE organization_cnpj = '<cnpj>' AND created_at >= '<data>'
GROUP BY 1,2,3,4,5,6 ORDER BY created_at DESC LIMIT 50
```

   O ticket do problema tem `via = 'Conversa paralela'`, `sem_email = 1` e o mesmo `requester_id` dos tickets de WhatsApp. Os tickets por formulário/e-mail têm outro `requester_id`.
2. Autores e datas das respostas (horário de Brasília): `regexp_matches(comments_formatted::text, 'Atualizado por: ([^\n]+)', 'g')`. As sem "(privado)" são as respostas públicas que não chegaram.
3. Envios automáticos (email-service): `SELECT id, created_at, status, application, template_id, subject FROM email_replications WHERE "to"::text ILIKE '%<email>%' ORDER BY created_at DESC LIMIT 50` (`prd_atendimento_canais_email_service`). `SENT` = aceito pelo SMTP da HubSpot. Pegar um envio **posterior** à reclamação para validar com o cliente.
4. Opt-out: algum `BLOCKED_OPTOUT` no passo 3? A empresa existe no contato-service (`company_identifier.code`)?
5. Na tela do Zendesk: o perfil do WhatsApp sem identidade de e-mail.

## O que fazer

1. ACR: **PRD-180493** (vincular `Problem/Incident`, PRC *is caused by* a ACR).
2. Pedir ao CS o ajuste cadastral: mesclar o perfil do WhatsApp no perfil com e-mail e reenviar a última resposta pública do ticket.
3. Comentar no PRC (modelo abaixo): causa, envio automático posterior para validar com o cliente e a orientação ao CS (e-mail do cliente como solicitante ao abrir conversa paralela vinda do WhatsApp). Sem automação no Zendesk (decisão do dev em 01/12/2026).
4. Responsável: Glener. Preencher antes `customfield_43868` = `{"id":"69249","child":{"id":"69250"}}` (Macrotema/Microtema, exigido na Em Andamento 231), depois `Solved` (121) com os campos de indevido do [[PRD-165493 - Cliente não recebe e-mail - caixa do destinatário cheia (552)|playbook do 552]].
5. Fechar a ACR (Finalizar 651) com origem "Não foi identificado problema no produto" (`38670`), **nunca "Defeito"** (gera outro card), causa "Não se aplica" (`55046`), não crítica, Produto e Subproduto = Atendimento e-mail › Zendesk (`55805`/`55839`).
6. Se o cliente disser que nem o envio automático chegou: abrir PRC para o time de HubSpot (a Engenharia Canais não tem permissão no portal de envio, ver [[envios-no-hubspot]]).

### Comentário padrão

> Análise realizada para o cliente <nome> (<empresa>, CNPJ <cnpj>, e-mail <e-mail>).
>
> **Causa:** duplicidade de cadastro no Zendesk. O cliente tinha um perfil para o WhatsApp (só com telefone) e outro para o e-mail. O ticket <ticket> foi aberto como conversa paralela a partir do atendimento de WhatsApp e, por isso, nascia com o perfil do WhatsApp como solicitante. Sem e-mail nesse perfil, as respostas públicas (<datas>) ficavam registradas no ticket, mas não havia endereço para enviá-las. Não houve falha nem bloqueio no disparo.
>
> **Ajuste:** o cadastro foi unificado no Zendesk e as novas respostas e notas fiscais serão enviadas corretamente ao e-mail do cliente.
>
> **Envios automáticos:** o cliente recebeu e-mail da Contabilizei depois da data da solicitação: <data/hora>, "<assunto>", enviado com sucesso. Por gentileza, confirmem com o cliente se recebeu essa notificação. Se não recebeu, nos avisem: nesse caso abriremos um chamado para o time de HubSpot, responsável pelo portal de envio.
>
> **Orientação ao CS:** ao abrir uma conversa paralela a partir de um atendimento de WhatsApp, coloquem o e-mail do cliente como solicitante do novo ticket.
>
> Causa raiz vinculada: PRD-180493.

## Ocorrências

- PRC-155922 (2026-11-24, WEBINVEST, tickets 30341873 → 30342513, perfis `22216795109020` x `381250498120`) — deu origem ao padrão; envio automático posterior: guia avulsa de 25/11/2026 11:50.
- PRC-156117 (2026-11-26, WESLEY EMIDIO, tickets 30455665 e 29426508) — pedido direto de cadastrar o e-mail no Zendesk (sem reclamação de envio). O cliente tinha **3 usuários**; o dev mesclou todos no `28104871665308`. Sem envio automático posterior à abertura (último em 15/11), então o comentário não pediu validação com o cliente; anexados os prints dos usuários antes da mesclagem.
- PRC-156002 (2026-11-25, CARLA CAMILO SOCIEDADE INDIVIDUAL DE ADVOCACIA, tickets 30376078 e 30442157, perfis `29117947926044` (WhatsApp, solicitante de todos os 21 tickets) x `28820349279260` (e-mail, só 2 formulários de jul/2026)) — veio como falha **bidirecional**: além de não receber, o e-mail de teste dela para suporte@ não virou ticket. O cadastro duplicado explica só a ida; a volta precisa ser vista nos suspensos do Zendesk / spam do Workspace. Nenhum envio do email-service nem do agrupamento para ela (plano BP), então não há envio automático para validar com a cliente. Após a mescla, o e-mail ficou **não verificado** no Zendesk: isso não impede as notificações (a verificação só vale para o login na central de ajuda); conferir só que ele é o e-mail principal. Fechado em 02/12/2026 como indevido, com o inbound (suspensos) deixado para o CS.
- PRC-157202 (2026-12-09, DOMINIC DA VEIGA PUGGI LTDA, ticket 30433803 "Agendamento de Ligação", conversa paralela do WhatsApp 30433672; perfis `30535392771612` (WhatsApp, só telefone) x `30534734795164` (e-mail)) — reincidência do PRC-156186 (26/11, arquivado por falta de informação). 3 respostas públicas em 25/11 sem nenhum evento `Notification` nos audits. Nenhum envio do email-service para o cliente. Veio sugerido como PRD-165493 (envio sem bounce): o `via = Conversa paralela` no banco já diferencia. O merge pela Sustentação do admin deu 422 no sentido e-mail → WhatsApp (o perfil com e-mail tem `external_id`) e passou invertido, WhatsApp → e-mail (ver [[sustentacao-zendesk-merge-usuarios]]). Fechado em 10/12/2026 como indevido.
