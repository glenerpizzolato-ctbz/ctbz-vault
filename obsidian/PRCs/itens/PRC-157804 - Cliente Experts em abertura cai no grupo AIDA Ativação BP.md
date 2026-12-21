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

## Outras PRCs mapeadas (board de canais, 2026-12-21)

Varredura das 144 PRCs com Assigned Squad Engenharia Canais criadas desde 24/10, cruzando o CNPJ de cada uma (e os tickets citados nas que não têm CNPJ) com os tickets de WhatsApp `plano:experts` que têm a assinatura do bug (`cliente_em_abertura` + `sys_grupo_carteira_desconhecida_exp` + `escalated_to_ai` + `support_ativ_migr`), pelo banco `prd_crm_atendimento_zendesk.tickets` (o dataset `sbox_bi_atendimento_zendesk` do BigQuery negou acesso nesse dia).

| PRC | Bate? | Por quê |
| --- | --- | --- |
| PRC-157804 | Sim (origem) | Tickets 30580847 (04/12) e 30601390 (07/12). |
| PRC-155947 | Empresa afetada, PRC de outro assunto | Ticket 30287339 (12/11) tem a assinatura e o caminho "Contabilidade → 2 Falar com minha Assessoria" no menu sem Jira; a PRC (24/11) pede o cadastro do telefone da sócia e já está na ACR PRD-169300. Não entra em `ocorrencias`. |
| PRC-157812 | Não, causa diferente | Cliente BP (Avançado) respondendo o ativo `nf_recorrente_unica_1` do experts-nfs (tag `sys_retorno_ativo`), que tem fila de retorno fixa Faturamento [WhatsApp] Experts para qualquer plano; não passa pela Ativação Inbound e a v11 não resolve. Causa já levantada no comentário de 18/12 do chamado. Só `relates to` com a PRC-157804. |
| PRC-155439 | Não | Tickets Experts em ROC [Ativação] [WhatsApp] [Experts], que é o destino certo do ramo Experts. |
| Demais (incl. PRC-155205, 156004, 156810, 157230, 154768, 155961, 157547, 157912, 154066) | Não | Nenhum ticket citado tem a assinatura; causas próprias (ACRs já ligadas). |

Conclusão: o bug quase não vira PRC, porque o gatilho Onboarding Carteira Desconhecida tira o ticket da AIDA BP na hora e ele é atendido no Onboarding [Experts]; o impacto real está nos ~485 tickets, não nos chamados.

### Virada e encerramento (2026-12-21)

- O Glener liberou o `Pointer | Ativacao Inbound - Wpp Shared` para todos irem à v11. Defeito PRD-184005 concluído (`Released`, pediu causa raiz `Falha de codificação`, item `Novo` e produto `Atendimento Zendesk / Identificação do Cliente`) e PRC-157804 fechado com `Solved` (N3 `Experts - CRM / WhatsApp - Comportamento não esperado`, ofensor `ultimate`, produto `Atendimento WhatsApp / Clientes Experts em Ativação`, `Devido`). Evidências do E2E no PRD-184009.
- Falta conferir em 24–48 h que os tickets com a assinatura (`plano:experts` + `cliente_em_abertura` + `sys_grupo_carteira_desconhecida_exp` + `escalated_to_ai`) pararam de surgir.

### Teste E2E da v11 (2026-12-21, 16:40 BRT)

- Impersonate do CNPJ 68572982000120 (Experts, `abertura=true`, `jiraFinalizado=false`) no telefone de teste, pelo `bots-api` via Kong (rota liberada no kong-config !748, consumidor `bruno-experts-to-bots-api`).
- WhatsApp: "Oi" → "Contabilidade" → menu sem Jira (começa em "2 Falar com minha Assessoria") → "2". Mesmo caminho do bug.
- Ticket **30805027**: o bot derrubou em **31714889423900 (AIDA [Ativação] [Experts])**, não no 29248799750812 (BP). Depois o gatilho de Onboarding Carteira Desconhecida moveu para Onboarding [WhatsApp] [Experts] (5318567086108). **Resultado = esperado.**
- Mesmo com o "Oi" no segundo :30, foi para a IA Experts; não testei o ramo Inbound Humano (`serviceStatus`).
- Impersonate removido e ticket fechado sem CSAT (`zd_fechar_teste.py`).

## O que não é desta causa

Os tickets do comentário de 18/12 (30769526, 30769773, 30770626, 30770930, 30768565) foram derrubados pelo bot em `Experts - Grupo Padrão` (`15320473247900`) ou outro grupo Experts, sem passar pela Ativação Inbound, e foram para Atendimento [Ativação] pelo gatilho `32666447499164` (criado em 17/12, inativado em 18/12). Esse segundo problema é só do gatilho. Ver também [[menu-inic-experts-ramificacoes]] e [[roteamento-n1-ativacao-soci]].

## Correção em andamento (2026-12-21)

- Glener criou `Wpp Shared | Ativacao Inbound v11 | 157804` (`6b29707a2bb66931eb428ad6`): `possuiAcessoExperts is true` → ramo Experts (`flagRolloutIAAtivExp`); senão → `plano` contém EXPERT → Experts; senão → BP V2. Canário no `Pointer | Ativacao Inbound` (nó `telefone` in `+555596981032`/`+5555996981032` → v11; demais → v10).
- Revisão: o nó `COUNT_BUSINESS_HOUR_TAGS` manda `>= 1` para o novo nó `possuiAcessoExperts`, mas o `*` pula direto para o nó `plano` (na v10 os dois iam para o mesmo nó). Com contagem 0/vazia o Experts do ramo empresa volta a cair no BP: os dois ramos devem ir para o `possuiAcessoExperts`.
- `Escalate | Inbound Humano - Wpp Ativ Migr` usa `statusJira` (vem também da consulta CNPJ) e no ELSE olha `plano` de novo, mas os dois lados vão para Atendimento [Ativação] (`5318551320604`): sem efeito no grupo.
- Teste do ramo empresa precisa de telefone ligado a empresa Experts ativa em abertura; o impersonate do `bots-api` está quebrado pelo Kong desde 15/12 (ver [[testes-roteamento-bp-n1-n2]]).
