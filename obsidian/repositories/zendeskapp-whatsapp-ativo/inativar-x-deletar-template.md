---
name: inativar-x-deletar-template
description: Como a listagem de templates separa Inativar (só banco) de Deletar (remove da Meta) e bloqueia o Ativar dos removidos da Meta
metadata:
  type: reference
tags:
  - zendeskapp-whatsapp-ativo
  - whatsapp-templates
---

# Inativar x Deletar template

- Os dois botões da aba Ativo usam o mesmo componente `InactivateTemplate` e a mesma rota do atendimento-zendesk, `PATCH .../whatsapp-templates/disable`. A diferença é a query `dont_remove_in_meta`: **Inativar** manda `true` (só inativa no banco); **Deletar** (prop `removeInMeta`) manda `false`, e o backend publica em `atendimento-zendesk.p2p.whatsapp-template-inativado` para o worker remover da Meta e marcar `is_deleted_in_meta`.
- Sem a flag, o backend remove da Meta por padrão: qualquer chamada nova à rota de disable precisa decidir o valor explicitamente.
- Na aba Inativo, o `ActivateTemplate` recebe `deletedInMeta` (campo `isDeletedInMeta` da listagem) e fica desabilitado. O backend também barra com 400 no `/enable`.
- A listagem devolve `isDeletedInMeta` desde o atendimento-zendesk!321 (PRD-182660, 14/12/2026).
- MRs: !53 (botões) e !54 (Ativar desabilitado), 2026-12-14.

## E2E em dev (PRD-182664, 14/12/2026: 5/5 OK)

- **Tela:** `https://contabilizei1637606740.zendesk.com/agent/apps/zendeskapp-whatsapp-ativo` (o slug é `zendeskapp-whatsapp-ativo`, não `whatsapp-ativo`), aba Templates WhatsApp, pelo Claude in Chrome. O app roda num iframe: o `find`/`read_page` não enxerga os elementos, então clicar por coordenada e conferir a chamada com `read_network_requests` (padrão `disable`/`enable`, a query mostra `dont_remove_in_meta`).
- **Massa:** criar pela rota (`POST .../whatsapp-templates`, `EXPERTS`, `UTILITY`, só BODY) com prefixo `zz_e2e_<card>_`, pelo JWT do `.env` do repositório (mesmo harness de [[testes-e2e-remocao-templates-meta]]). Nunca testar o Deletar em template que não seja de teste: o banco de dev tem os mesmos ids de prd e a WABA é a mesma ([[chave-meta-graph-api]]).
- **Conferência:** Graph API com o `TESTE_META_API_KEY` do `.env` do atendimento-zendesk voltou a funcionar em 14/12/2026 (a remoção aparece em ~15 s, sem cache) e `mensagem_ativa_template.is_deleted_in_meta` no `dev_crm_atendimento_zendesk`.
- **Limpeza pela tela:** reativar o template só inativado e deletá-lo.
- **Achado:** `.btn-danger` não tem estilo `:disabled` no `design-system.css`, então o Confirmar do Deletar desabilitado parece clicável (não dispara nada). O tooltip nativo (`title`) do Ativar desabilitado não aparece em captura.
- Evidências no card: comentário com 5 prints, GIF do fluxo e o `.txt` com Meta/banco/API.
