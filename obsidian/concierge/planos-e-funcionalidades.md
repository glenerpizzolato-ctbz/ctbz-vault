---
name: planos-e-funcionalidades
description: "Qual plano (Experts, BP = Básico/Padrão/Avançado, Multibenefícios, Premium, Contador Parceiro) tem acesso a qual funcionalidade do ecossistema Concierge/Copilot: porta de entrada, quem atende (Concierge Experts no canais-adk x AIDA no aida-back x humano), qual copilot o assessor recebe, copilot actions e o app do Zendesk, com a regra no código"
metadata:
  type: reference
tags:
  - concierge
  - copilot
  - planos
fonte: "código na master de 14/12/2026 (aida-back strategy_picker.py, canais_adk_mode.py; zendesk-agents agents.mapping.ts, prod.ts, actions-ai-flag.service.ts; canais-adk cd-skill.switch.ts) e notas ultimate/*"
atualizado_em: 2026-12-14
---

# Planos × funcionalidades

Quem decide é uma cadeia, não um lugar só: a **Ultimate** escolhe o grupo do Zendesk pelo plano e pelas flags da empresa; o **zendesk-agents** escolhe o agente pelo **grupo** (não olha o plano); o **aida-back** escolhe a estratégia pelo plano (`organization_plano`) e pelo modo do atendente (`ai_flag`). Visão geral em [[ecossistema-concierge]].

## Resposta curta

- **BP (Básico/Padrão/Avançado) e Multibenefícios** são atendidos pela **AIDA do aida-back** (estratégia ADK via contador-inteligente ou Default/Jarvis). O copilot do assessor desses planos também é do **aida-back**. Nunca passam pelo `concierge_experts` nem pelo agente `copilot` do canais-adk.
- **Experts com a flag `allow_concierge_experts`** caem no **Concierge Experts** (agente `concierge_experts` no **canais-adk**), sem o menu da Ultimate. O copilot do assessor Experts é o agente `copilot` do **canais-adk** quando o ticket tem `canais_adk_mode` (ConfigCat); senão, o Jarvis legado do aida-back. Pelo comentário em `concierge_service.py` o legado Experts "não atende mais", então na prática é o canais-adk.
- **Copilot actions** (Central de Ações do app) **não depende de plano**: liga pelo `ai_flag.actions` do **responsável** do ticket (`zendesk-agents actions-ai-flag.service.ts`) e roda sempre o `copilot_actions_agent` do canais-adk. O gatilho automático mais comum é a classificação `NOTA FISCAL`.
- **App do Zendesk** (`zendeskapp-concierge`) aparece em todo ticket; não esconde abas nem ações por plano. Só a tag `plano:experts` muda o comportamento da resposta de transferência.

## Tabela

| Plano | Porta de entrada | Quem atende o cliente | Copilot do assessor | Copilot actions | Regra no código |
| --- | --- | --- | --- | --- | --- |
| Experts com `allow_concierge_experts` | Ultimate autentica e pula o menu | Grupo `Concierge Experts [EXPERTS]` (`29190745372444`) → `concierge_experts` no canais-adk (NF, NF exterior, cancelamento, recálculo de guia, CD com `allow_concierge_experts_cd`, retorno de aviso de guias). Transbordo: `Assessores/Hubs [Experts]` (`5318557219868`) ou Corujão (`15341738418332`) fora do horário | `copilot` do canais-adk (com `canais_adk_mode`) ou Jarvis legado | Sim, se o responsável tem `ai_flag.actions` | Ultimate `Wpp Exp \| Menu Inic` + `FLAGS_V2`; `zendesk-agents agents.mapping.ts`; `aida-back strategy_picker.py` |
| Experts sem a flag | Ultimate, menu Experts | Menu: NF IA (agentes NF no canais-adk v3 ou contabilizei-agents legado), Triagem IA [Experts] (`experts_triagem_agent`, contabilizei-agents) ou grupo humano | Igual à linha de cima | Igual | vault [[menu-inic-experts-ramificacoes]] |
| Experts em autopilot no aida-back | — | O aida-back **transfere para humano** ("Ticket experts autopilot"); só a ativação de Experts segue para o ADK (`ativacao_atender_expert`) | — | — | `pre_check_ticket`, `_expert_segue_para_a_ativacao` em `concierge_service.py` |
| BP (Básico, Padrão, Avançado) com WhatsApp | Ultimate | Grupo `AIDA Geral [WhatsApp] [BP]` (`22427993443100`) → aida-back autopilot: `ConciergeAdkStrategy` (contador-inteligente, por `adk_mode`, ativação, Bank, NF) ou `ConciergeDefaultStrategy` (Jarvis). Ativação: `AIDA [Ativação] [WhatsApp] [BP]`. NF: `Nota Fiscal IA [BP]` → `experts_nfs_agent` (contabilizei-agents legado) | Do aida-back (ADK ou Default/Jarvis) | Sim, se o responsável tem `ai_flag.actions` | `aida-back strategy_picker.py`, `strategy_picker_adk.py` |
| Multibenefícios | Ultimate | Igual ao BP (sem desvio próprio) | aida-back | Idem | `strategy_picker_adk.py` |
| Básico sem WhatsApp | Ultimate | Mensagem "Seu plano atual não possui atendimento via WhatsApp" e encerra (o retorno de ativo não checa plano) | — | — | Ultimate `Journey router` |
| Premium | Ultimate | aida-back: Fortaleza/Joinville recebem o WhatsApp do contador e encerra; demais seguem gates do contador parceiro | — | — | `validar_empresa_premium` |
| Contador Parceiro (`HUMAN_CP`) | Ultimate | `ReRoute Ticket` (IA); o Concierge bloqueia o plano (`PRD-145020`) | — | — | — |
| Qualquer plano, atendente sem `ai_flag` | — | Humano, sem IA (o aida-back ignora a mensagem) | Nenhum | Não | `is_valid_message_to_process` |

## Copibook / consultor

O `copilot_consultor` (dúvida de processo do assessor, knowledge book de processos, canais-adk) é liberado por atendente em `copilot_flags` (tela Liberações do Copilot do admin), independente do plano do cliente.

## Pontos em aberto

- Valores reais das flags no ConfigCat (`canais_adk_mode`, `adk_mode`, `rollout_exp_remoc_menu`) e quantos CNPJs têm `allow_concierge_experts` em prd: auditar com `GET /shared/v2/flags-empresas/by-flag/allow_concierge_experts` no bots-api.
- Se Experts sem a flag ainda passam pela `Triagem IA [Experts]` hoje.
