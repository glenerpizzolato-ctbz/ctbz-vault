---
name: chave-meta-graph-api
description: Secrets da Meta (erro 5258004 = app arquivado, não token revogado) usadas pelo atendimento-zendesk; a chave da Sunshine remove template na Meta (DELETE por nome, validado em dev), o token da Graph API de dev não tem WABA atribuída Decisão: usar a Graph API direto; passo a passo para atribuir a WABA ao usuário de sistema.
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

## Dev e prd na mesma WABA (descoberto em 2026-12-11)

Os templates de **dev** (app Sunshine `648338400217fa020b39ea31`) também estão na WABA de prd `200488796490155`: `GET /200488796490155/message_templates?name=zero_pendencia` com o token de prd devolve o template de dev. Em prd, os templates de todas as integrações (CORE, EXPERTS, ATIVACAO_MIGRACAO, AVISOS, SURVEY, OUVIDORIA…) estão nessa WABA. Consequências: um ID de WABA só (`APP_SERVICES_META_WABA_ID`, padrão `200488796490155`) e **remover sempre por `hsm_id`**, nunca só pelo nome, para dev não apagar template de prd. Implementação no PRD-182439 (!317, !318, !319).

## Correção: o banco de dev tem os mesmos ids do de prd (descoberto em 2026-12-11)

Remover por `hsm_id` **não** basta para proteger prd. O banco de dev (`dev_crm_atendimento_zendesk`) é quase uma cópia do de prd: **5.868 dos 6.269 templates têm o mesmo id** nos dois, e 4.298 deles estão ativos em prd e na Meta. O worker de dev consegue remover na Meta (os testes e2e da PRD-182439 removeram por ele). Por isso, inativar em dev um template com id compartilhado, sem `dont_remove_in_meta=true`, **apaga o template de prd**.

- Até 2026-12-11 isso não tinha acontecido: o worker de dev só removeu `zz_e2e_prd182439_*`.
- Em dev, inativar sempre com `dont_remove_in_meta=true` até existir uma trava. Opções de trava: desligar a remoção em dev, ou só remover o que não existe em prd.
- Retrato de 2026-12-11, com 4.831 templates na Meta:
  - 401 templates só de dev, 72 deles na Meta (limpeza na [[PRD-182498]]).
  - 68 templates na Meta sem nenhum banco (limpeza na [[PRD-182499]]).
  - 13 templates ativos em dev já foram removidos da Meta pela limpeza de prd. Em dev, `is_deleted_in_meta` continua `false`, então um envio com eles vai falhar.

## Uso de um template (template_analytics)

`GET /v25.0/{waba}/template_analytics?start=<unix>&end=<unix>&granularity=DAILY&template_ids=[...]&metric_types=["SENT","DELIVERED","READ"]`, com o token de prd.

- No máximo 10 ids por chamada.
- `start` precisa estar dentro dos últimos 90 dias (usar 89; 90 exatos dá 400, subcode `4182005`).
- O dado vem com cerca de 1 dia de atraso.
- Antes de confiar em zeros, consultar um template sabidamente usado como controle (ex: `csat_retorna_atendimento_0` teve 128 mil envios em 89 dias).

## App do token desativado (2026-12-14)

A listagem `GET /v25.0/200488796490155/message_templates` com o `TESTE_META_API_KEY` passou a voltar `400` code 200, subcode `5258004`: "API access deactivated. To reactivate, go to the My Apps page to unarchive it". O app dono do token foi arquivado; desarquivar em developers.facebook.com → My Apps (precisa de admin do app). Bloqueou a recontagem da [[PRD-182498]]. Antes de qualquer remoção, conferir se o token do worker (`APP_SERVICES_META_JWT_TOKEN`) é do mesmo app. Rotina de remoção virou a skill `clean-meta-templates`.

**Atualização (2026-12-14, 12:34 UTC):** o token Meta do `atz-worker-whatsapp-ativo-dev` também é do app desativado. A remoção pelo tópico falha com o mesmo `5258004`, e o consumer dá nack e reentrega sem backoff (cerca de 2 por segundo). Para parar, usar `gcloud pubsub subscriptions seek atendimento-zendesk.sub.remover-template-meta --project contabilizei-crm-dev --time=<agora>`. Não testado em prd: se o token de prd for do mesmo app, toda inativação em prd vai falhar a remoção na Meta e ficar em loop até `Tentativas esgotadas` (1h).

**Revalidação (2026-12-14, 13:46 UTC): token não está revogado, o app está arquivado.** O erro `code 200 / subcode 5258004` ("API access deactivated… unarchive it") é de **app arquivado** em developers.facebook.com → My Apps, e não de token revogado. Token revogado ou expirado daria `code 190` (`OAuthException`, subcodes 458/460/463). Por isso o Business Manager mostra o token como válido. O app arquivado bloqueia até o `debug_token` e o `/me` (testados com o `TESTE_META_API_KEY`).
- Em prd o worker falhou de 12:44 a 13:39 UTC (114 erros, todos `5258004`). Os 5 `pos_*` continuam `ativo = false` e `is_deleted_in_meta = false`. Ao todo, 229 inativos em prd estão nesse estado (a maioria é anterior à queda).
- **Correção:** a criação de template **com header de mídia** (IMAGE/VIDEO/DOCUMENT) **também** depende desse token. O `CreateTemplateMediaHeaderService` faz o upload resumível em `MetaUploadsApiService` (`/{appId}/uploads`, com `APP_SERVICES_META_JWT_TOKEN` no `meta/client.ts`) para gerar o `header_handle`. Com o app arquivado, essa criação falha. Só a criação sem mídia (pela Sunshine) segue normal. Não houve criação com mídia em prd nos últimos 30 dias (sem log de `header_handle gerado`), então a falha ainda não apareceu nos logs.
- Para reativar: um admin do app desarquiva em My Apps (app de dev: `437613517305740`; o ID do app de prd não foi registrado). Depois, testar com um `GET /200488796490155/message_templates?limit=1` e republicar a remoção dos inativos.

- **App desarquivado (2026-12-14, cerca de 13:50 UTC):** a listagem e o `debug_token` voltaram `200`. O token é válido, sem expiração, `SYSTEM_USER` do app `437613517305740` (Conversions-API-Contabilizei), o mesmo app de dev. Em prd o worker removeu `pos_r4a` às 13:50:33 numa nova tentativa. `pos_f2b`, `pos_f4b`, `pos_r3a`, `pos_r3b` e `cad_f5b` já tinham sido descartados (`Tentativas esgotadas`) e seguem `APPROVED` na Meta com `is_deleted_in_meta = false`: é preciso republicar `{ id, name, publishedAt }` no tópico de `contabilizei-crm`.

## Template "sem banco" pode ser a versão viva de um ativo (2026-12-14)

Na recontagem da [[PRD-182499]], 6 dos 68 templates sem id em nenhum banco têm nome e idioma de um template **ativo em prd** cujo id não está mais na Meta (ex: `experts_aniversario_cliente`). Como o envio é por nome + idioma, o "órfão" é o que a Meta usa de fato. Antes de remover órfãos, cruzar também por nome, não só por id; e nunca remover pela Sunshine (DELETE por nome) quando o nome existe no banco.

**Confirmado em prd (2026-12-14, 12:44 UTC):** o worker de prd também falha com `5258004`. Cinco templates foram inativados pelo `/disable` em prd entre 12:44 e 12:53 UTC (`pos_f2b`, `pos_f4b`, `pos_r3a`, `pos_r3b`, `pos_r4a`, squad de pós-venda). O consumer tenta de novo a cada 15 a 20 s e desiste depois de 1h (`Tentativas esgotadas`). Eles ficam `ativo = false` e `is_deleted_in_meta = false`, ocupando vaga na Meta. Envio e criação de template não são afetados, porque passam pela Sunshine (um template foi criado e aprovado em prd na mesma manhã). Depois que o app for reativado, republicar `{ id, name, publishedAt }` desses ids no tópico de `contabilizei-crm`. A queda aconteceu entre 2026-12-11 19:25 UTC (última remoção com sucesso) e 2026-12-14 12:05 UTC.
