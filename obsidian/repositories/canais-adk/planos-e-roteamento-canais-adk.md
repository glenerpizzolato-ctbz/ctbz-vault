---
name: planos-e-roteamento-canais-adk
description: "Qual plano de cliente (Experts x Básico/Padrão/Multibenefícios, o BP) cai em qual agente: Concierge e copilot do canais-adk são só Experts; o copilot do BP roda no aida-back (Jarvis ou contador-inteligente), nunca no canais-adk; onde cada decisão está no código (zendesk-agents, aida-back strategy_picker, cd-skill.switch)"
metadata:
  type: reference
tags:
  - canais-adk
  - concierge
  - copilot
  - planos
  - aida-back
  - zendesk-agents
repositorio: canais-adk
retrato: "canais-adk 75b6601 (2026-12-09), aida-back 04406c225 (2026-12-14), zendesk-agents 6322301 (2026-12-14)"
---

# Plano do cliente x agente (canais-adk)

Resposta curta: **tudo o que roda no canais-adk é do Plano Experts.** O canais-adk quase não decide plano: quem escolhe o agente é quem chama (zendesk-agents pelo grupo do Zendesk, aida-back pela estratégia). Dentro do canais-adk o plano só pesa no subagente de certificado digital e na rota do aviso de guias. Visão geral do ecossistema em [[ecossistema-concierge]] e [[planos-e-funcionalidades]].

## Tabela

| Plano / situação | WhatsApp com a IA na frente (autopilot) | Sugestão ao atendente humano (copilot) |
|---|---|---|
| **Experts** (`plano` contém "expert", ex. `EXPERT_ESSENCIAL`, `EXPERT_PRO`) | `concierge_experts` no canais-adk, quando o ticket está no grupo Zendesk `CONCIERGE_EXPERTS` | aida-back → `copilot` do canais-adk, se o ticket tem `canais_adk_mode = true`; senão a estratégia Experts legada (Jarvis) do aida-back |
| **Básico, Padrão, Multibenefícios (BP/"B/P/M")** e demais | Não é o canais-adk: é o aida-back (estratégia `ConciergeDefaultStrategy`, o Jarvis, ou `ConciergeAdkStrategy`, que chama o ADK do **contador-inteligente** em `CONTADOR_INTELIGENTE_HOST`) | Também no aida-back (mesmas estratégias); **o copilot do BP não roda no canais-adk** |
| Emissão de NF por grupo de NF IA | Grupos `NF_IA_EXPERTS_V3_NACIONAL`/`_EXTERIOR` e `NF_IA_MASSIVO_V1` → agentes de NF v3 e massivo do canais-adk (todos Experts: o transbordo é `EXPERTS_ASSESSORES_HUBS` ou `FATURAMENTO_EXPERTS`). O grupo `NF_IA_BP` ainda aponta para `experts_nfs_agent`, que é servido pelo **contabilizei-agents** legado, não pelo canais-adk | n/a |

## Onde cada decisão está

1. **Concierge (WhatsApp Experts)**: o zendesk-agents liga o grupo `CONCIERGE_EXPERTS` ao agente `concierge_experts` em `src/modules/ai-agent/agents.mapping.ts` e manda para o canais-adk porque o id está em `CANAIS_ADK_AGENTS` (`src/modules/contabilizei-agents/agents-service.router.ts`). O canais-adk **não confere o plano** antes de atender: quem garante que só cliente Experts chega é o que põe o ticket no grupo (fora do canais-adk; pistas: a tag `allow_concierge_experts` no ticket, lida em `zendesk-agents/src/modules/customer-summary/eligibility.service.ts`, e a flag de empresa `allow_concierge_experts` em `flags_empresas_v2` do bots-api, citada em `src/domain/feature-flags/cd-skill.switch.ts`). O prompt assume Experts ("assistente virtual do Plano Experts").
2. **Copilot**: `aida-back/contabilizeiai/services/concierge/strategies/strategy_picker.py` (`pick_concierge_strategy`). Se `is_experts_strategy` (`contabilizeiai/utils/zendesk_utils.py:220`: `organization_plano` do ticket contém `EXPERT`, ou as tags de plano, **e** `ai_mode == COPILOT`) e `is_canais_adk_mode(ticket)` (campo `canais_adk_mode` do doc `zendesk_controle_ticket` no Firestore, `services/concierge/canais_adk_mode.py`), usa `ConciergeCopilotExpertsCanaisAdk` → `canais_agent_service.py` → `CanaisAdkClient` com o agente `copilot`. Se é Experts sem a flag, cai em `ConciergeCopilotExperts` (Jarvis legado). Fora do Experts: `is_adk_strategy` → `ConciergeAdkStrategy` (contador-inteligente) ou `ConciergeDefaultStrategy`.
3. **A flag `canais_adk_mode`** é avaliada no ConfigCat (flag `canais_adk_mode`) por CNPJ, com os atributos `is_experts` e `assignee_email`, e gravada no ticket em `zendesk_ticket_service.py` (`__update_canais_adk_mode`); no simulador vem do request. O comentário do aida-back diz que o Experts legado "não atende mais", então na prática o copilot Experts é o do canais-adk.
4. **Subagente de certificado digital**: `cdRoteavel(isExperts, cnpj, liberadoPorFlag)` em `src/domain/feature-flags/cd-skill.switch.ts:45`, chamado no `beforeAgent` do Concierge. Exige `CD_SKILL_ENABLED=true` **e** (cliente Experts **ou** `CD_SKILL_FASE >= 7`) **e** (flag de empresa `allow_concierge_experts_cd` no bots-api **ou** CNPJ na `CD_SKILL_ALLOWLIST_CNPJ` **ou** dentro de `CD_SKILL_ROLLOUT_PCT`). "Experts" é `isExperts(plano)` = `/expert/i` no `plano` que o bots-api devolve (`src/domain/empresa/empresa.types.ts:27`, mesma regra do emissor-whatsapp); empresa que não carregou conta como não Experts. Hoje (dev e prd) a fase é 2, então só Experts.
5. **Retorno do aviso de guias**: `ehTemplateDeGuiasExperts` (`src/domain/feature-flags/retorno-ativo-guias.switch.ts`) liga a rota só para os 8 templates de guias Experts; o template de B/P/M e os demais avisos ficam de fora.
6. **Platform-actions (recálculo de guia)**: sem eixo de plano nem de sessão; vale para todo atendimento do Concierge, só o kill switch `PLATFORM_ACTIONS_DISABLED` desliga (`src/domain/feature-flags/platform-actions.switch.ts`).
7. **Transferência por tool (agentes de NF/massivo)**: `transfer_to_human` (`src/application/tools/zendesk/transfer-to-human.tool.ts:87`) resolve o grupo pelo parâmetro, depois `system_transfer_group_id` da sessão e, por último, `user_plano === 'bp'` → `ZENDESK_BP_DEFAULT_TRANSFER_GROUP_ID`, senão o grupo Experts padrão. É o único ponto em que "BP" aparece no código do canais-adk, e só como fallback de grupo.
8. **Customer summary e copilot consultor**: sem regra de plano no canais-adk; o zendesk-agents decide quando chamar (o resumo usa a tag `allow_concierge_experts`).
