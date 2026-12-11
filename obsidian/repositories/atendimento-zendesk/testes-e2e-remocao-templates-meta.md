---
name: testes-e2e-remocao-templates-meta
description: "Como testar em dev a remoção de templates de WhatsApp na Meta ao inativar (PRD-182439): rotas do app whatsapp-ativo pelo Kong antigo com JWT, massa criada pela própria rota (Sunshine → Meta), conferência na Graph API e no banco, e a armadilha do pod antigo no rollout"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - whatsapp-ativo
  - tests
criado_em: 2026-12-11
---

# E2E da remoção de templates na Meta (PRD-182439)

Resultado de 2026-12-11 na [PRD-182444](https://contabilizeicontabilidade.atlassian.net/browse/PRD-182444): 17/17 casos (P, C1 a C6), com anexo.

- **Chamada:** `https://atendimento-dev.ctbz.com.br/atendimento/zendesk/apps/whatsapp-ativo/api/v1/zendeskapps/whatsapp-ativo/whatsapp-templates` (`POST` cria, `PATCH /disable`, `PATCH /enable`), com JWT HS256 do consumer dos apps (`iss` 2a7ed7a5-…, `sub` como texto igual ao `x-zendesk-user-id`, `x-zendesk-user-role: admin`). O secret é o `JWT_SECRET_KEY` (escopo dev) do projeto GitLab `zendeskapp-warnings-and-messages`. Detalhes em [[autenticacao-kong-jwt]].
- **Massa:** criar pela própria rota (`POST`, integração `EXPERTS`, `UTILITY`, só BODY): cria na Meta pela Sunshine e grava no banco com o id da Meta. Prefixo `zz_e2e_prd182439_`. Dev e prd dividem a WABA `200488796490155`, então o template de teste aparece na Meta de prd; por isso o próprio teste termina inativando (removendo) tudo.
- **Conferência:** Graph API `GET /v25.0/{waba}/message_templates?name=` com o token de prd (`TESTE_META_API_KEY` do `.env`) e o banco `dev_crm_atendimento_zendesk` (`mensagem_ativa_template.is_deleted_in_meta`, auditoria em `mensagem_ativa_template_audit`). A remoção leva ~2 s depois do `PATCH`. Logs: `MetaTemplatesApiService - removendo/template removido na Meta` no `atz-worker-whatsapp-ativo-dev` (projeto `contabilizei-dev-01`).
- **Token de dev:** em 11/12/2026 o token Meta do worker de dev já tinha a WABA atribuída (removeu sem erro).
- **Armadilha (rodada 1):** um deploy na develop no meio do teste deixa o pod web antigo atendendo até o SIGTERM; a requisição que cai nele roda o código velho (sem publicar o evento). Antes de rodar, conferir pelos logs que só o ReplicaSet novo de `atendimento-zendesk-dev` está respondendo (pods com `Nest application successfully started` depois do deploy e `Desligamento (SIGTERM): concluido` nos antigos).
- **Harness:** Python só com a biblioteca padrão (`api.py` + `run.py`), com segredos em arquivos 600 no scratchpad, apagados no fim; as chamadas ficam num JSONL sem token.
