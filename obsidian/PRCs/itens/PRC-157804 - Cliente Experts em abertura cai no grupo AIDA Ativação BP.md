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
acr: "[[PRD-184004]]"
ocorrencias:
  - PRC-157804
qtd_ocorrencias: 1
ultima_ocorrencia: 2026-12-16
conferido_em: 2026-12-18
---

# Cliente Experts em abertura cai no grupo AIDA Ativação BP

## Sintoma

Ticket de WhatsApp de cliente Experts (empresa ativa, SOCI não finalizado) aparece nos eventos com o grupo `AIDA 24/7 [Ativação] [WhatsApp] [BP]` (`29248799750812`), atribuído ao Contador Inteligente, e no mesmo segundo vai para `Onboarding [Experts]` (`5318567086108`) pelo gatilho `15790914183964` (Onboarding Carteira Desconhecida, tag `gatilho_acionado_onboarding_exp`). Exemplo: ticket 30601390 (07/12, SOCI-537554 em `Aguardando Cliente (Prefeitura)`).

## Causa (confirmada no dialogue builder em 2026-12-21)

- Caminho: empresa Experts ativa com `abertura=true` e `jiraFinalizado=false` → `Wpp Exp | Menu Inic` menu sem Jira → **2 Falar com minha Assessoria** → `Pointer | Ativacao Inbound - Wpp Shared`. A trilha do bot não tem contagem nem `fetch 1st processo` (ramo da empresa, por CNPJ).
- `Pointer | Ativacao Inbound - Wpp Shared` (`673d356b4a876ce1756ac515`) aponta, para todos os telefones, para `Wpp Shared | Ativacao Inbound v10 | 176795` (`6afc9cace8f9c0c6f5cb5021`). Nele: business hours → nó `…1464` **`plano` stringIncludes `EXPERT`** → `flagRolloutIAAtivExp` (IA Experts ou `Escalate | Inbound Humano`, drops por status); senão → nó `…17fc` `flagRolloutAtivacaoInboundBP` (sempre true) → `Escalate | IA BP V2 - Wpp Ativ Migr` (`29248799750812`).
- `plano` só é gravado pelas integrações do ramo de processo (`[atnd-zd] GET | fetch 1st processo`, `… Experts - Exp`, `Contabilizei - Experts - Identificação - Dados processos`) e por `autenticar empresa por telefone` / `[bots-api] Empresa | Get Dados Empresa`. A consulta CNPJ do ramo da empresa (`[pltf-crm] GET | consulta CNPJ - Shared` / `POST | autentica CNPJ - Shared`) grava `categoriaPlano`, `possuiAcessoExperts`, `possuiAcessoBasicoPadraoMultibeneficios`, `jiraFinalizado`, `aberturaEmpresa` e `statusJira`, **mas não `plano`**. Então Experts vindo do menu sem Jira chega com `plano` vazio e cai no ramo BP. Por isso nenhum desses tickets vai para a IA Experts (`31714889423900`) nem para os drops por status.
- Começou em **2026-10-24** (primeiro ticket 30051000), quando o item 2 do menu sem Jira passou a apontar para a Ativação Inbound. Até 17/11 caía no `AIDA [Ativação] [WhatsApp] [BP]` (`29248769628572`); com a virada da PRD-176795 ([[testes-roteamento-bp-n1-n2]]) passou a cair no 24/7 (`29248799750812`). A PRD-176795 só trocou o destino, não criou o problema.
- Volume (BigQuery, tags `plano:experts` + `sys_grupo_carteira_desconhecida_exp` + `cliente_em_abertura`): ~146 tickets de 10/11 a 17/11 no grupo antigo e ~265 de 18/11 a 17/12 no 24/7, ~10–25 por dia útil. Quase todos saem pelo gatilho `15790914183964`/`15790924374172` para Onboarding [Experts].
- O gatilho `32666447499164` ("[EXPERTS] [ATRIBUIÇÃO] Ativação - Cliente em Abertura") criado em 17/12 era um remendo no Zendesk; foi inativado em 18/12 por puxar clientes com carteira ongoing.

## Como confirmar

1. Skill `analyze-activation-drop` com o ticket (empresa ativa, sem contagem na trilha, menu sem a opção 1).
2. `raw_tb_ticket_events` (BigQuery, D-1): `Change group_id` com `via = WhatsApp` para `29248799750812` e logo depois `via = Rule` `15790914183964`.

## Correção

No bot (dialogue builder, `[prod] ctbz wpp main`), numa versão nova da `Ativacao Inbound` (v11) ligada pelo Pointer: antes do nó `plano`, uma condição `possuiAcessoExperts is true` → ramo Experts (`flagRolloutIAAtivExp`); senão → nó `plano` como hoje. O `statusJira` da consulta CNPJ já alimenta os drops do `Inbound Humano`. Alternativa: desviar o item 2 do menu sem Jira para o fluxo Experts.

## O que não é desta causa

Os tickets do comentário de 18/12 (30769526, 30769773, 30770626, 30770930, 30768565) foram derrubados pelo bot em `Experts - Grupo Padrão` (`15320473247900`) ou outro grupo Experts, sem passar pela Ativação Inbound, e foram para Atendimento [Ativação] pelo gatilho `32666447499164` (criado em 17/12, inativado em 18/12). Esse segundo problema é só do gatilho. Ver também [[menu-inic-experts-ramificacoes]] e [[roteamento-n1-ativacao-soci]].

## Correção em andamento (2026-12-21)

- Glener criou `Wpp Shared | Ativacao Inbound v11 | 157804` (`6b29707a2bb66931eb428ad6`): `possuiAcessoExperts is true` → ramo Experts (`flagRolloutIAAtivExp`); senão → `plano` contém EXPERT → Experts; senão → BP V2. Canário no `Pointer | Ativacao Inbound` (nó `telefone` in `+555596981032`/`+5555996981032` → v11; demais → v10).
- Revisão: o nó `COUNT_BUSINESS_HOUR_TAGS` manda `>= 1` para o novo nó `possuiAcessoExperts`, mas o `*` pula direto para o nó `plano` (na v10 os dois iam para o mesmo nó). Com contagem 0/vazia o Experts do ramo empresa volta a cair no BP: os dois ramos devem ir para o `possuiAcessoExperts`.
- `Escalate | Inbound Humano - Wpp Ativ Migr` usa `statusJira` (vem também da consulta CNPJ) e no ELSE olha `plano` de novo, mas os dois lados vão para Atendimento [Ativação] (`5318551320604`): sem efeito no grupo.
- Teste do ramo empresa precisa de telefone ligado a empresa Experts ativa em abertura; o impersonate do `bots-api` está quebrado pelo Kong desde 15/12 (ver [[testes-roteamento-bp-n1-n2]]).
