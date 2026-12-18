---
name: grupos-assessores-experts
description: Grupos (filas) do Zendesk de prd ligados aos assessores Experts, incluindo as filas de e-mail criadas em 2026-11-19, e o que o termo "filas novas de assessores" provavelmente indica
metadata:
  type: reference
tags: [zendesk, experts, assessores, grupos]
---

# Grupos de assessores Experts no Zendesk (prd)

No Zendesk, "fila" = **grupo** (`group_id`). Levantado em 2026-12-18 com a skill `find-zendesk-group --name "assessor"`.

| Grupo | Qtd | Criado | Observação |
| --- | --- | --- | --- |
| `Onboarding Assessor 01..16 [WhatsApp] [Experts]` | 16 | 2024-08-09 | uma fila por carteira/assessor no WhatsApp (ex: 01 = `15340470355740`) |
| `Onboarding Assessor 01..16 [E-mail] [Experts]` | 16 | **2026-11-19** | o par de e-mail das mesmas carteiras (ex: 01 = `31958009072540`); provavelmente o que a operação chama de "filas novas de assessores" |
| `Assessores/Hubs [WhatsApp] [Experts]` | 1 | 2022-07-11 | fila geral (usada também pelos ativos de guias) |
| `Assessores Experts` | 1 | 2025-03-07 | só para separar visões (assessores de C1) |
| `PROIBIDO ATRIBUIR TICKETS / AGENTES ___ \| Assessores [E-mail] [Experts]` | 1 | — | fila antiga de e-mail, que não deve receber ticket |

## Contexto da criação (nov/2026)

- PRC-155492 (2026-11-17): pedido de caixas no canal ON para atender o cliente Experts "360 desde o momento 0" (onboarding/migração), um assessor por cliente.
- PRC-156647 e PRC-157194 (dez/2026): tickets caindo em `PROIBIDO ATRIBUIR...` ou não aparecendo em aberto na "carteira 05", ou seja, roteamento para as filas por assessor ainda sendo ajustado.
- PRD-177124: ajuste de gatilhos de Onboarding e redesenho do fluxo (em pausa).

Não há definição oficial do termo no vault nem na base de conhecimento; a ligação "filas novas = grupos de e-mail por assessor" é inferida pela data de criação.
