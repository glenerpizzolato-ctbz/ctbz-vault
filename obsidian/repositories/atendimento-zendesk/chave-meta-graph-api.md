---
name: chave-meta-graph-api
description: Secrets da Meta usadas pelo atendimento-zendesk; a chave da Sunshine remove template na Meta (DELETE por nome, validado em dev), o token da Graph API de dev não tem WABA atribuída Decisão: usar a Graph API direto; passo a passo para atribuir a WABA ao usuário de sistema.
metadata:
  type: reference
tags: [atendimento-zendesk, meta, whatsapp, templates]
---

# Chave da Meta (Graph API) no atendimento-zendesk

Os templates são criados pela **Sunshine** (`/v1/apps/{appId}/integrations/{integrationId}/messageTemplates`, `sunshine-whatsapp-template-api.service.ts`), não direto na Meta. A chamada direta à Meta hoje só é o upload resumível (`MetaUploadsApiService`, `/{appId}/uploads`).

## Secrets diretas da Meta (k8s-configmap)

- `APP_SERVICES_META_JWT_TOKEN` (atendimento-zendesk, todos os workers): prd `atendimentozendeskprdcrmprdpdp_APP_SERVICES_META_JWT_TOKEN` (projeto 1046698394190); dev `atendimentozendeskdevcrmdevdvp_...` e `atzworkerwhatsappativodevcrmdevdvp_...` (projeto 642208929799, `contabilizei-sm-dev`).
- `WHATSAPP_TEMPLATE_NAMESPACE` (atendimento-zendesk, dev/prd): namespace dos templates, não é credencial.
- `META_APP_SECRET` e `META_VERIFY_TOKEN` (contato-service, dev/prd): validação de webhook da Meta, não chamam a Graph API.

O usuário não tem leitura no Secret Manager `contabilizei-sm-dev`.

## Validação da chave de dev (2026-12-11)

`debug_token`: válida, sem expiração, `SYSTEM_USER` `atnd_zendesk_web_dev`, app `437613517305740` (Conversions-API-Contabilizei), escopos `business_management`, `whatsapp_business_management`, `whatsapp_business_messaging`. **Mas sem nenhum ativo atribuído**: `me/assigned_whatsapp_business_accounts` vazio, `me/businesses` vazio, e `GET /{template_id}` de um template de dev (`zero_pendencia`, 2053736638672574) retorna erro 100/33. Ou seja, não consegue listar, criar nem deletar template até um admin do Business Manager atribuir a WABA ao usuário de sistema (permissão "Gerenciar templates"/controle total).

## Remoção de template pela Sunshine (validado em 2026-12-11, dev)

A chave da Sunshine (`APP_SERVICES_SUNSHINE_APP_KEY`/`SECRET`, app dev `648338400217fa020b39ea31`, integração Main `65d3529d445e0f21a6125f6b`) **remove template na Meta**, sem precisar do token da Graph API.

- `POST /v1/apps/{app}/integrations/{integ}/messageTemplates` criou `zz_teste_delete_permissao_20261211` (id Meta `1884384206094151`, PENDING).
- `DELETE /v1/apps/{app}/integrations/{integ}/messageTemplates/{name}` → `200 {}`.
- Prova de que removeu na Meta: um segundo DELETE (v1.1) voltou `400 Message Template Not Found ... for this account`, e recriar com o mesmo nome voltou `400 Message template language is being deleted`.
- **Armadilha**: o `GET .../messageTemplates?name=` da Sunshine continuou listando o template como PENDING por vários minutos depois do DELETE (cache). Não usar a listagem para confirmar a remoção; o 200 do DELETE e o 400 "Not Found" num DELETE repetido (tratar como sucesso idempotente) são o sinal.
- O DELETE é por **nome** (remove todas as línguas daquele nome na WABA da integração). Templates de integrações diferentes podem estar em WABAs diferentes: remover pela integração do template.

## Dar acesso à WABA para o usuário de sistema (decisão 2026-12-11: usar a Graph API direto, pelo rate limit apertado da Sunshine)

business.facebook.com/settings → Usuários → Usuários do sistema → `atnd_zendesk_web_dev` (prd: o usuário de sistema do token de prd) → Atribuir ativos → Contas do WhatsApp → WABA → permissão de modelos de mensagem (ou controle total) → Atribuir. O token atual não precisa ser regerado (já tem `whatsapp_business_management`). O ID da WABA fica em Contas → Contas do WhatsApp. Só dá para atribuir se a WABA estiver no mesmo Business Manager do usuário de sistema (ou compartilhada com ele). Conferir com `GET /me/assigned_whatsapp_business_accounts` e `GET /{waba_id}/message_templates?limit=1`.

## Remoção pela Graph API em prd (validado em 2026-12-11)

Token de prd (`APP_SERVICES_META_JWT_TOKEN` de prd, usuário de sistema `atnd_zendesk_web_prd`, escopos `business_management`, `whatsapp_business_management`, `whatsapp_business_messaging`, `paid_marketing_messages`, `whatsapp_business_manage_events`) **cria e remove template** na WABA `200488796490155` ("Contabilizei - Zendesk Prod").

- `POST /v25.0/200488796490155/message_templates` → `200 {"id":"2113237669374205","status":"PENDING"}` (`zz_teste_delete_permissao_prd_20261211`).
- `DELETE /v25.0/200488796490155/message_templates?hsm_id=<id>&name=<nome>` → `200 {"success":true}`; na hora a listagem por nome vem vazia e o `GET /{id}` dá erro 100/33 (sem cache, diferente da Sunshine).
- DELETE repetido → `400` code 100, subcode `2593002` "Message template not found": tratar como sucesso idempotente.
- **Armadilha**: `me/assigned_whatsapp_business_accounts` e `me/businesses` vêm vazios mesmo com acesso; não usar para validar. Testar direto com `GET /{waba_id}/message_templates`.
- O ID da WABA não está no código do atendimento-zendesk; foi achado em outros repositórios. As WABAs `2822220831483505` e `759180866579504` (citadas em outros repos) não são acessíveis por esse token.
