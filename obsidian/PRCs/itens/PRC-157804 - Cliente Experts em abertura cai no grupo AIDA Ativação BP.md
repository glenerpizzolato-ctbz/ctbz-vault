---
name: prc-experts-em-abertura-cai-aida-ativacao-bp
description: "PRC — cliente Experts com empresa ativa em abertura (jiraFinalizado=false) que escolhe '2 Falar com minha Assessoria' no menu sem Jira é derrubado pelo bot main no grupo de IA de Ativação BP (29248769628572 até 17/11, 29248799750812 depois); o gatilho de Onboarding Carteira Desconhecida tira na hora. Desde 2026-10-24"
metadata:
  type: reference
tags:
  - prc
  - whatsapp
  - ultimate
  - ativacao
canal:
  - wpp
dominio:
  - atendimento
sistemas:
  - ultimate
  - zendesk
acr: "a definir"
ocorrencias:
  - PRC-157804
qtd_ocorrencias: 1
ultima_ocorrencia: 2026-12-16
conferido_em: 2026-12-18
---

# Cliente Experts em abertura cai no grupo AIDA Ativação BP

## Sintoma

Ticket de WhatsApp de cliente Experts (empresa ativa, SOCI não finalizado) aparece nos eventos com o grupo `AIDA 24/7 [Ativação] [WhatsApp] [BP]` (`29248799750812`), atribuído ao Contador Inteligente, e no mesmo segundo vai para `Onboarding [Experts]` (`5318567086108`) pelo gatilho `15790914183964` (Onboarding Carteira Desconhecida, tag `gatilho_acionado_onboarding_exp`). Exemplo: ticket 30601390 (07/12, SOCI-537554 em `Aguardando Cliente (Prefeitura)`).

## Causa (confirmada pelos dados, nó exato provável)

- Caminho: empresa Experts ativa com `abertura=true` e `jiraFinalizado=false` → `Wpp Exp | Menu Inic` menu sem Jira → **2 Falar com minha Assessoria** → `Pointer | Ativacao Inbound - Wpp Shared`. A trilha do bot não tem contagem nem `fetch 1st processo` (ramo da empresa, por CNPJ).
- No `Wpp Shared | Ativacao Inbound`, a separação Experts x BP olha o `plano` do processo, que só é preenchido pelo ramo de contagem por telefone. Vazio → "plano sem EXPERT" → ramo BP → `flagRolloutAtivacaoInboundBP` (sempre true) → `Escalate | IA BP …`. Por isso nenhum desses tickets vai para a IA Experts (`31714889423900`) nem para os drops por status. **Confirmar a condição no reply** (leitura pelo dashboard, [[dashboard-read-api]]).
- Começou em **2026-10-24** (primeiro ticket 30051000), quando o item 2 do menu sem Jira passou a apontar para a Ativação Inbound. Até 17/11 caía no `AIDA [Ativação] [WhatsApp] [BP]` (`29248769628572`); com a virada da PRD-176795 ([[testes-roteamento-bp-n1-n2]]) passou a cair no 24/7 (`29248799750812`). A PRD-176795 só trocou o destino, não criou o problema.
- Volume (BigQuery, tags `plano:experts` + `sys_grupo_carteira_desconhecida_exp` + `cliente_em_abertura`): ~146 tickets de 10/11 a 17/11 no grupo antigo e ~265 de 18/11 a 17/12 no 24/7, ~10–25 por dia útil. Quase todos saem pelo gatilho `15790914183964`/`15790924374172` para Onboarding [Experts].
- O gatilho `32666447499164` ("[EXPERTS] [ATRIBUIÇÃO] Ativação - Cliente em Abertura") criado em 17/12 era um remendo no Zendesk; foi inativado em 18/12 por puxar clientes com carteira ongoing.

## Como confirmar

1. Skill `analyze-activation-drop` com o ticket (empresa ativa, sem contagem na trilha, menu sem a opção 1).
2. `raw_tb_ticket_events` (BigQuery, D-1): `Change group_id` com `via = WhatsApp` para `29248799750812` e logo depois `via = Rule` `15790914183964`.

## Correção

No bot (dialogue builder, `[prod] ctbz wpp main`): no `Wpp Shared | Ativacao Inbound`, decidir Experts x BP também pelo plano da empresa autenticada (`possuiAcessoExperts` / plano da consulta CNPJ) quando o `plano` do processo estiver vazio, ou desviar o item 2 do menu sem Jira para o fluxo Experts (rollout IA Experts + drops por `statusJira` da consulta CNPJ). Ver também [[menu-inic-experts-ramificacoes]] e [[roteamento-n1-ativacao-soci]].
