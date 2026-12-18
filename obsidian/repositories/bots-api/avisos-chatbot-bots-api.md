---
name: avisos-chatbot-bots-api
description: "Mensagens de aviso do bot de WhatsApp (Avisos do Chatbot): tabela warning_messages e rotas do bots-api, tela do experts-admin e onde a Ultimate as exibe (só no Menu Inic Experts); a checagem aceita plano (bp/experts) a partir do MR !172"
metadata:
  type: reference
tags:
  - bots-api
  - experts-admin
  - ultimate
  - avisos-chatbot
---

# Avisos do Chatbot (warning messages)

Não confundir com o app de Avisos e Mensagens do Zendesk (`zendeskapp-warnings-and-messages`, para atendentes no ticket): este é o aviso mostrado ao **cliente** no bot de WhatsApp.

- **bots-api** `src/domain/ultimateai/warning-messages/`: tabela `warning_messages` (id, created_at, starting_at, ending_at, message; migration `0018`), CRUD em `/ultimate-ai/v1/warning-messages` e `GET …/check-warning-message` → `{hasWarningMessage, message}` com a mensagem ativa mais recente. Cache diário `warning_message:AAAA-MM-DD` (1h), invalidado em create/update/delete. Janelas não podem se sobrepor (409, PRD-157805). As mesmas rotas existem sob `/bff` com Keycloak para o admin. Bruno em `docs/bruno/ultimate-ai/warning-messages/`.
- **experts-admin** `src/modules/AvisosChatbot/`: tela de cadastro (lista com ativas/agendadas/expiradas, formulário de janela + texto de até 500 caracteres) via `/api/bots-api/…` → `/bff/…`.
- **Ultimate**: o bot main só chama a checagem dentro do `Wpp Exp | Menu Inic v56`, depois de carteira e horário comercial. BP (que o Journey router manda direto para a AIDA) nunca vê aviso. A checagem não recebe dado do cliente: quem define o público é a posição do nó.
- **Plano (MR !172, 18/12/2026, draft)**: coluna `plan` (enum `warning_messages_plans`: `ALL | BP | EXPERTS`, default `EXPERTS` pela migration `0025`, para aviso criado sem plano não chegar ao BP; as linhas antigas viraram `EXPERTS` na `0024`). O check aceita `?bp=true` / `?experts=true` (vale `ALL` + o plano pedido); sem nenhum dos dois, ALL mais EXPERTS (chamada do Menu Inic). O 409 só ocorre se os planos se cruzam (BP e EXPERTS coexistem; ALL conflita com todos). Cache antigo sem `plan` falha no parse e cai no banco. Nomes do schema em inglês, a pedido do usuário. Tela no experts-admin: MR !17 (campo `plan`). MR: https://gitlab.com/ctbz/experts/atendimento-canais/bots-api/-/merge_requests/172
- Plano para levar o aviso para antes do Journey router com público por plano (18/12/2026): artefato [[avisos-antes-do-router]].
- **Em andamento (PRD-183805, 18/12/2026)**: bots-api !172 (sub-task PRD-183806) e experts-admin !17 (PRD-183807), ambos em draft. Contrato final: coluna `plan` (enum `warning_messages_plans`: `ALL | BP | EXPERTS`, default `EXPERTS`; existentes viram `EXPERTS`), checagem com `bp`/`experts` (`z.stringbool`); **sem parâmetros vale `ALL` + `EXPERTS`** (a chamada atual do Menu Inic não vê aviso só de BP). 409 só quando os planos se cruzam. No admin, o campo aparece como "Público" (Todos/BP/Experts), obrigatório. Deploy: !172 antes do !17, depois a Ultimate.
