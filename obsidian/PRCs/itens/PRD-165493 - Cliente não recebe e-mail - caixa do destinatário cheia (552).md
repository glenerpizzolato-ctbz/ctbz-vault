---
name: prc-email-outbound-caixa-destinatario-cheia-552
description: PRC — e-mail enviado pelo Zendesk volta com "Código do status 552, a caixa de entrada do destinatário está cheia" (MAILBOX_FULL); problema do provedor do cliente, indevido para a Engenharia Canais; orientar o solicitante e fechar na ACR de indevidos PRD-165493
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
  - PRC-155696
  - PRC-155412
qtd_ocorrencias: 2
ultima_ocorrencia: 2026-11-19
---

# Cliente não recebe e-mail — caixa do destinatário cheia (552)

> [!info] Diferença para os casos parecidos
> Aqui o e-mail **sai da Contabilizei** (resposta do ticket no Zendesk) e é recusado pelo provedor do cliente. Se o problema é o cliente **enviar** para nós, veja [[PRD-167733 - Cliente não consegue enviar email - cai no spam do atendimento.experts]] e [[PRD-168171 - Cliente não consegue enviar email - bloqueio de spam no provedor do cliente]].

## Sintoma

- O atendente responde o ticket e o Zendesk mostra no evento do e-mail: "E-mail rejeitado pelo servidor de destinatário. **Código do status: 552.** A caixa de entrada do destinatário está cheia."
- O chamado costuma vir como "CLIENTE NÃO RECEBE E-MAILS", com o link do ticket, prioridade Crítica e, às vezes, Ouvidoria = Sim.

## Causa

- O 552 é o `MAILBOX_FULL` do Zendesk ([Email Notifications: Delivery Status Reference](https://developer.zendesk.com/api-reference/ticketing/tickets/email_notifications), [artigo de suporte](https://support.zendesk.com/hc/en-us/articles/7917145637530)): o servidor do destinatário recusou porque a caixa atingiu o limite de armazenamento.
- O envio pela Contabilizei ocorreu normalmente; não há falha no Zendesk nem na integração. **Chamado indevido** para a Engenharia Canais.
- No iCloud a cota do e-mail é a mesma de fotos e backups, então a caixa enche sem a cliente perceber.

## Como confirmar

Conferir o ticket no banco do atendimento-zendesk (prod, só leitura):

```sql
SELECT id, status, requester_email, organization_cnpj, group_name, updated_at,
       position('552' in comments::text) > 0 AS tem_552
FROM tickets WHERE id = <ticket> LIMIT 1
```

`tem_552 = t` e o e-mail do requester igual ao do chamado confirmam o caso. Observar o `group_name` (ex: `CS - Ouvidoria`): o retorno à cliente sai por esse grupo.

## O que fazer

1. Vincular a ACR de indevidos: `Problem/Incident` com `inwardIssue` = **PRD-165493** e `outwardIssue` = PRC (o PRC *is caused by* a ACR).
2. Comentar a orientação ao solicitante (modelo abaixo), trocando nome, e-mail, ticket e provedor.
3. Responsável: Glener.
4. `Solved` (transição 121) com os campos:
   - Devido ou Indevido? (`customfield_19805`) = Indevido `22183`
   - Resolução do chamado (`customfield_18429`) = Envio de orientações (indevido) `17921`
   - Classificação do chamado (N3) (`customfield_18430`) = Experts - CRM `39474` › Indevido `39475`
   - Tipo de chamado (`customfield_18460`) = Suporte a operação `18048`
   - Funcionalidade (`customfield_18681`) = Atendimento - E-mail `28569`
   - Grau do Impacto (`customfield_19493`) = Alto - Impactou Operação `20700`
   - Ofensor do Chamado (`customfield_21097`) = `["crm_chamado_indevido"]`

### Comentário padrão

> Análise realizada para a cliente <nome> (e-mail <e-mail>), ticket Zendesk <ticket>.
>
> A mensagem exibida no ticket ("E-mail rejeitado pelo servidor de destinatário. Código do status: 552. A caixa de entrada do destinatário está cheia") é o aviso padrão do Zendesk para falhas de entrega. Conforme a documentação oficial do Zendesk (Email Notifications: Delivery Status Reference), o código 552 corresponde a MAILBOX_FULL: o servidor de e-mail da cliente recusou a mensagem porque a caixa de entrada dela atingiu o limite de armazenamento. O envio pela Contabilizei ocorreu normalmente; a rejeição acontece do lado do provedor da cliente e não há falha no Zendesk nem na integração com a plataforma.
>
> Orientação ao solicitante: contatar a cliente por outro canal (WhatsApp ou telefone) e solicitar que libere espaço na caixa de entrada do <e-mail>. Após a liberação, basta reenviar a mensagem adicionando uma nova resposta pública no ticket. Caso a cliente prefira, também é possível cadastrar outro endereço de e-mail como principal no perfil dela. Referências: https://developer.zendesk.com/api-reference/ticketing/tickets/email_notifications e https://support.zendesk.com/hc/en-us/articles/7917145637530.
>
> Causa raiz vinculada: PRD-165493 - [QD3/26] [Atendimento] Indevidos.

## Ocorrências

- PRC-155696 (2026-11-19, telmagambe@hotmail.com, ticket 30367616) — fechado como indevido; deu origem ao padrão.
- PRC-155412 (2026-11-17, lih.porfirio@icloud.com, ticket 30167020, grupo CS - Ouvidoria) — mesmo padrão, orientação adaptada ao iCloud.

## ACR para vincular

[PRD-165493](https://contabilizeicontabilidade.atlassian.net/browse/PRD-165493) — [QD3/26] [Atendimento] Indevidos.
