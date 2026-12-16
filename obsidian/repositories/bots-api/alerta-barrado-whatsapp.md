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

## Caso: empresa inativa com telefone internacional cai no "plano sem WhatsApp" (2026-12-15)

Ticket `30708040` (CNPJ `60213941000135`, plano AVANCADO, status INATIVO, WhatsApp +54 Argentina, tag `sys_flag_international`). Em vez do fluxo de inativos, o cliente recebeu "Seu plano atual não possui atendimento via WhatsApp". Trilha pelos logs do load balancer:

1. A `buscar-por-telefone` com o número real (`+549…`) volta 0 empresas, porque o cadastro da empresa guarda o número truncado como se fosse brasileiro (`54935181083`, DDD 54).
2. O bot cai em `fluxos/experts/flags/tel-internacional/find` (tabela `flags_telefone_internacional`, ver [[PRD-172999 - Cadastro de telefone internacional]]), acha o CNPJ e segue pela consulta CNPJ (`crm-web …/dados-cliente/experts/cnpj/<cnpj>`), warmup e flags.
3. **A `POST /autenticacao/basico-padrao`, que devolve `statusBot: EMPRESA_INATIVA` e leva ao fluxo de inativos, nunca é chamada nesse caminho.** Chamando a rota com o telefone no formato do cadastro (`+5554935181083`), ela devolve `EMPRESA_INATIVA` certinho.

A `POST …/flags/tel-internacional/find` (atendimento-zendesk, `FlagTelefoneInternacionalService.find`, conferido em `origin/master` 979941840 em 2026-12-15) **não olha status de empresa**: normaliza o telefone com `libphonenumber-js` (E.164) e devolve todos os CNPJs da `flags_telefone_internacional` com aquele telefone (`{quantidade, listaCNPJs}`). A tabela só tem `cnpj`, `telefone` e datas, sem status nem plano, então empresa inativa entra na lista igual à ativa. Quem diz se está inativa é a consulta CNPJ ou a autenticação.

Conclusão: o caminho do telefone internacional pula a checagem de inatividade e o roteador barra pelo plano. Falta conferir no dialogue builder de prd qual nó depois da consulta CNPJ manda para a mensagem de plano (precisa da sessão do dashboard, com aprovação).

Mapa do caso (BR x internacional hoje x desejado, opções de correção): [[inativo-tel-internacional-plano-sem-whatsapp]].

**Correção (2026-12-15, [[PRD-182915]]):** condição no final do `Id Empresa Auth` manda empresa inativa para o ponteiro `Cliente Inativo`. Detalhes e o caso de borda de 2+ inativas: [[inativos-telefone-internacional]].
