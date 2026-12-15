---
name: concierge-copilot-aida-front
description: "Telas do aida-front ligadas ao concierge/copilot: Controle Copilot (/copilot-control, edita a ai_flag dos assessores pelo POST /supervisor/flag do aida-back) e Simulador (/simulador, /supervisor/simulate-chat/start e /async/simulate-chat), com o que cada uma lê e grava"
metadata:
  type: reference
tags:
  - aida-front
  - copilot
  - concierge
  - ai-flag
repositorio: aida-front
retrato: "master do GitLab ctbz/inteligencia-artificial/atendimento/aida-front lida pela API em 2026-12-14"
atualizado_em: 2026-12-14
---

# Concierge e copilot no aida-front

O `aida-front` (painel do supervisor da AIDA, React, login no Keycloak) migrou do Bitbucket para o GitLab: `ctbz/inteligencia-artificial/atendimento/aida-front` (branch `master`). O clone em `~/repositories/aida-front` ainda aponta para o Bitbucket e parou em 2026-05-05; ler pelo GitLab (`glab api .../repository/files/<arquivo>/raw?ref=master`) ou trocar o remote. Back-end: [[concierge-e-copilot-aida-back]].

## Controle Copilot (`/copilot-control`)

- `src/page/supervisor/copilotControl/` (`CopilotControl.tsx`, `service.ts`, `hooks/useCopilotFlags.ts`, `types.ts`), rota em `src/App.tsx` com `ProtectedRoute screenName="copilot-control"` (permissão por tela no aida-back).
- Lista os assessores lendo direto a coleção Firestore `ai_flag` (filtro "Apenas ativos" = `active == true`) e mostra o histórico de cada flag.
- Cria/edita pelo `POST /supervisor/flag` do aida-back (`ConciergeService.save_ai_flag`), corpo `{email, tipo: "copilot", supervisionado, resposta_automatica, actions, consultor, consultor_admin, active}`.
- É aqui que se liga o **copilot** de um assessor e o **envio automático** (`resposta_automatica`), além das flags `actions` (módulo de ações) e `consultor`/`consultor_admin` do `zendeskapp-concierge`. Sem `ai_flag` ativa, o aida-back não gera sugestão para os tickets do assessor.
- `src/hooks/supervisor/useAiFlag.ts` lê as flags que **não** são copilot (autopilot) para outras telas.

## Simulador (`/simulador`)

- `src/page/supervisor/simulador/` (`Simulador.tsx`, `payloads.ts`, `formSimulacao.ts`): conversa de teste com a IA.
- `POST /supervisor/simulate-chat/start` cria o doc de controle "de memória" (CNPJ, uidc/CPF, `origem_ativacao`, `group_id`, `jarvis_model`, `embedding_model`, `rag_source`) e `POST /supervisor/async/simulate-chat` manda cada mensagem; o resultado é lido em `GET /supervisor/simulate-chat/<request_id>`.
- Limite: o simulador não tem ticket do Zendesk, então nunca exercita o **copilot Experts** (legado ou canais-adk); só Default/Jarvis e ADK. Detalhe na armadilha de [[concierge-e-copilot-aida-back]].
- `group_id` ausente faz o back cair no tema `FATURAMENTO_E_PAGAMENTO` sem aviso (comentário em `payloads.ts`).

Há também `simulador-off/` (Atendimento OFF, [[ecossistema-atendimento-off]]) e `docs/CONCIERGE_AI_PULSE.md` no repo.

Relacionadas: [[_aida-front-indice|aida-front]], [[dependencias-aida-front]], [[ecossistema-concierge]].
