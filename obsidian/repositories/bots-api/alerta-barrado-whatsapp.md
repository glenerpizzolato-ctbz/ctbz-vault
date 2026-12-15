---
name: alerta-barrado-whatsapp
description: "Origem do alerta 'Possível cliente com acesso barrado indevidamente no WhatsApp' (app bots-api no Chat Engenharia Canais | Alertas): módulo barrado-whatsapp do bots-api, regras, dedupe, como desligar e como investigar"
metadata:
  type: reference
tags:
  - bots-api
  - alertas
  - whatsapp
  - ultimate
conferido_em: 2026-12-01
---

# Alerta "Possível cliente com acesso barrado indevidamente no WhatsApp"

Mensagem do app `bots-api` no espaço do Google Chat **Engenharia Canais | Alertas** (Alerts - prod), no formato `ticket`, `conversationId` e `tags` (ex: `cnpj:… cnpj_zd:…`).

Vem do módulo `src/domain/zendesk/barrado-whatsapp/` do `bots-api` (só no `origin/master`; criado por Rafael Maestro em 2026-11-30, commit `a35bc49`). Motivação: clientes BASICO com abertura em andamento recebiam da Ultimate "Seu plano atual não possui atendimento via WhatsApp" em vez de ir para a ativação (novembro/2026).

## Como dispara

Consumer da subscription `bots-api.barrado-whatsapp.tickets` (tópico `zendesk-webhooks-tickets` do projeto CRM, retenção 600s). Precisa bater tudo:

1. ticket de WhatsApp com `sunshineConversationId`, no grupo `Inatividade [Shared]` (prd `18058034209180`, dev `18057902861724`) e com status `closed`;
2. alguma tag de identificação `cnpj_zd:`, `cnpj:`, `processo_id:` ou `processo:`;
3. no Firestore `zendesk_message` (até 3h antes da criação do ticket), a primeira resposta do bot depois da última mensagem do cliente começa com "Seu plano atual não possui atendimento via WhatsApp".

O contato barrado não abre ticket na hora: depois de 1h sem resposta o bot escala para `Inatividade [Shared]` e um gatilho fecha o ticket; é esse ticket que dispara a checagem.

- Dedupe: `barrado-whatsapp:<ticketId>` no Redis por 24h (liberada se o envio ao Chat falhar).
- Desligar sem deploy: `SET barrado-whatsapp:off 1` no Redis (`DEL` religa).
  - Pelo Kong, só com a apikey do consumer `bruno-experts-to-bots-api` (coleção Bruno do bots-api, pasta `infra/cache`): `POST /bots-api/infra/v1/cache/barrado-whatsapp:off` com `{"value": 1}` desliga e `DELETE` religa. Desde o PRD-182731 (dez/2026), a apikey de outros consumers leva 403.
- Log: `barradoWhatsappStep: 'alerted'`.
- Não consulta Plataforma nem Abertura: quem recebe confere o caso pelas tags (plano da empresa, processo de abertura). Bom ponto de partida: skills `find-company-whatsapp-auth` / `analyze-activation-drop` e [[retorno-ativo-plano-sem-whatsapp]] (quando o bloqueio de plano é esperado).

## Efeito colateral da regra de ativação do Básico

Desde 2026-11-30, o reply `Wpp Shared | Id Empresa Auth` manda para `Id Ativacao` todo Básico sem Jira de abertura finalizado, inclusive empresa ativa e migrada (`statusJira: null`). Esses clientes recebem "número não cadastrado" (não a mensagem de plano), então este alerta não os pega. Veja [[PRD-181977 - Cliente Básico ativo recebe número não cadastrado no WhatsApp (sem Jira de abertura finalizado)]].
