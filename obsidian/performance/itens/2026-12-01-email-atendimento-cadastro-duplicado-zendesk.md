---
name: 2026-12-01-email-atendimento-cadastro-duplicado-zendesk
description: "Investigação do PRC-155922 (cliente sem receber e-mail): a causa não era o disparo, e sim o cadastro duplicado no Zendesk que deixava as conversas paralelas abertas pelo WhatsApp sem e-mail; padrão medido em ~540 tickets em menos de um mês, ACR e playbook criados"
metadata:
  type: project
tags:
  - performance
titulo: "Cliente sem e-mail do atendimento: cadastro duplicado no Zendesk"
data: 2026-12-01
periodo: 2026QD3
categorias: [outros-times, processo]
impacto: alto
fontes: ["[[PRD-180493]]", "[[PRD-180493 - Cliente não recebe e-mail do atendimento - cadastro duplicado no Zendesk (WhatsApp sem e-mail)]]"]
---

# Cliente sem e-mail do atendimento: cadastro duplicado no Zendesk

## Contexto

O PRC-155922 (prioridade Crítica) relatava que o cliente não recebia nenhum e-mail da Contabilizei, nem no spam, inclusive respostas sobre um processo administrativo de NF. O pedido era investigar bounce e rejeição no servidor de disparo.

## O que fiz

- Cruzei, só com leitura em prod, os envios do email-service, o opt-out do contato-service e os tickets do atendimento-zendesk.
- Mostrei que os envios automáticos saíam (SENT, inclusive depois da reclamação) e que o problema estava no Zendesk: o cliente tinha um perfil de WhatsApp sem e-mail, e a conversa paralela da NF, aberta a partir do WhatsApp, herdava esse perfil. As respostas públicas nunca viravam e-mail, sem erro para o atendente.
- Medi o padrão na base: desde ~05/11/2026, 540 de 6.493 tickets de conversa paralela sem e-mail no solicitante (21 de 133 de NF).
- Abri a ACR PRD-180493 com a linha do tempo, a orientação ao CS e o playbook para os próximos casos.

## Resultado

- Causa raiz encontrada sem mexer no disparo, com a correção cadastral e a orientação de prevenção para o CS.
- Padrão com alcance de centenas de tickets por mês documentado para o atendimento.

## Evidências

- ACR [[PRD-180493]]; playbook [[PRD-180493 - Cliente não recebe e-mail do atendimento - cadastro duplicado no Zendesk (WhatsApp sem e-mail)]]; PRC-155922.
