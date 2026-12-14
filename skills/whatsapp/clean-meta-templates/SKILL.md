---
name: clean-meta-templates
description: Remove templates de WhatsApp da WABA da Meta (200488796490155, dividida por dev e prd) pela rotina segura - cruza a listagem da Meta com os bancos do atendimento-zendesk (escopo dev-only, templates só do banco de dev, ou prd-inactive, inativos do banco de prd), faz o backup dos components, publica a remoção no tópico atendimento-zendesk.p2p.whatsapp-template-inativado do projeto certo (o worker-whatsapp-ativo remove na Meta e marca is_deleted_in_meta) e valida na Meta, no banco e nos logs. Use quando o usuário pedir para remover/limpar templates da Meta, liberar vagas no limite de 6.000 da WABA ou rodar rotinas como PRD-182468 e PRD-182498.
argument-hint: "<escopo: dev-only|prd-inactive> [passo: plan|backup|publish|verify]"
---

# Remover templates de WhatsApp na Meta

Dev e prd usam a **mesma WABA** (`200488796490155`, limite de 6.000 templates). A remoção na Meta **não tem volta**. Contexto, histórico e armadilhas: notas do vault `repositories/atendimento-zendesk/chave-meta-graph-api.md` e `PRDs/itens/PRD-182468.md` (rotina de prd já executada, 440 removidos).

## Escopos

| Escopo | Quem entra | Projeto do tópico | Worker que remove |
|---|---|---|---|
| `dev-only` | templates do banco de **dev** cujo id **e** nome não existem no banco de prd, e que estão na Meta | `contabilizei-crm-dev` | `atz-worker-whatsapp-ativo-dev` (`contabilizei-dev-01`, ns `crm-dev`) |
| `prd-inactive` | inativos (`ativo = false`) do banco de prd que ainda estão na Meta | `contabilizei-crm` | `atz-worker-whatsapp-ativo-prd` (`contabilizei-prod-01`, ns `crm-prd`) |

**Regra de ouro:** o banco de dev é quase uma cópia do de prd (5.868 ids iguais em 2026-12). Pelo `dev-only`, só sai id que não existe em prd; o `publish` do script aborta se achar um id de prd no lote.

## Pré-requisitos

- `.env` do `~/repositories/atendimento-zendesk` com `TESTE_META_API_KEY` (Graph API) e `APP_SERVICES_SUNSHINE_APP_KEY`/`SECRET`. Se a Graph falhar, o script lista pela Sunshine (integração Main do app de dev, mesma WABA, já com `components`). Nunca exibir.
- Proxies dos bancos: `sql_crm_dev` (5434) e `sql_crm_prd` (5444), serviços `dev_crm_atendimento_zendesk` e `prd_crm_atendimento_zendesk`. Subir só o que faltar e derrubar no fim (regra do CLAUDE.md).
- `gcloud` autenticado com permissão de publicar no tópico.
- Antes de remover: confirmar com o time (mensagem no chat, canal pelo `comunicacao/_comunicacao-indice.md`) e com o usuário. Invocar a skill **não** autoriza o `publish --yes`.

## Passo a passo

Script: `python3 -I ~/.claude/skills/clean-meta-templates/scripts/meta_templates.py <cmd>`. Saída em `~/Downloads/skills/clean-meta-templates/<data>/`.

1. **Plano (recontagem):** `plan --scope dev-only` → `plan-dev-only.json` com os candidatos (id, nome, ativo, status no banco e na Meta), o total da WABA e quantos do escopo já não estão na Meta. Ordem: REJECTED → PENDING → APPROVED, por nome. Mostrar o resumo ao usuário e tirar da lista o que o time disser que ainda usa (editar o JSON).
    - **Uso em prd:** antes de pedir o ok ao time, procurar os nomes/ids no banco de prd em `mensagem_ativa.template` (guarda o nome; controle: `csat_retorna_atendimento_0`), `mensagem_ativa_lote`, `mensagem_ativa_flow`, `diagnostico_cliente_comunicado_template.template_nome`, `mensagem_ativa_workflow_config.template_id` e `mensagem_ativa_template_audit.template_id`.
2. **Backup (obrigatório):** `backup --plan <plan.json>` → `backup-<escopo>.json` com `components` de cada um (assert de cobertura). Anexar ao card do Jira e copiar para `~/ctbz-vault/obsidian/mensagem-ativa/backups/<data>-<descrição>-<PRD>.json`. Recriar um template: `POST /{waba}/message_templates` com `name`, `language`, `category`, `components` (header de mídia precisa de novo upload).
3. **Remover em lotes** (1 de teste, depois 10, 20, 50):
    - Inativos no banco: `publish --plan <plan.json> --only-inactive --from 0 --to 1` (dry run), revisar e repetir com `--yes`.
    - **O worker ignora template ativo no banco** (loga `foi reativado; não será removido na Meta`) e trata `not found` na Meta como sucesso (marca `is_deleted_in_meta`). Ativos precisam ser inativados antes.
    - Ativos no `dev-only`: `UPDATE mensagem_ativa_template set ativo = false where id in (...)` no banco de dev (sem linha de auditoria) e depois o `publish`; ou o card pede inativar pelo `PATCH .../whatsapp-templates/disable` do app whatsapp-ativo em dev, **sem** `dont_remove_in_meta` (chamada e JWT na nota `testes-e2e-remocao-templates-meta.md`), que deixa `ativo = false` no banco e publica o mesmo evento. Publicar direto no tópico remove na Meta mas deixa o template ativo no banco de dev.
    - No `prd-inactive` todos já estão inativos.
4. **Validar** depois de cada lote (30 a 60 s): `verify --plan <plan.json>` → total da WABA, quem ainda está na Meta e quem saiu sem `is_deleted_in_meta = true`. Logs do worker do escopo, filtrando só a remoção:
    - Sucesso: `MetaTemplatesApiService - template removido na Meta: <nome> (<id>)`.
    - Erro (nack, nova tentativa): `Erro ao remover o template na Meta`; desistência após 1 h: `Tentativas esgotadas`.
    - `gcloud logging read 'resource.labels.container_name:"atz-worker-whatsapp-ativo" AND jsonPayload.message:"template removido na Meta"' --project contabilizei-dev-01 --freshness=1h`
5. **Documentar** na nota do PRD (`PRDs/itens/<PRD>.md`): contagem antes/depois (a diferença tem que ser igual aos removidos), backup, tabela de lotes e falhas com motivo; comentar o resultado no card.

## Remoção pela Sunshine (sem o worker)

Quando a Graph API ou o worker estiverem sem acesso: `sunshine-delete --plan <plan.json> --from N --to M [--yes]`. Ele faz o DELETE por nome na integração Main do app Sunshine de dev (mesma WABA) e, no escopo `dev-only`, marca `ativo = false` e `is_deleted_in_meta = true` no banco de dev. Não grava auditoria.

- Trava: aborta se algum id **ou nome** do lote existir no banco de prd, porque o DELETE por nome apagaria o de prd.
- O DELETE leva **todas as línguas** do nome. Antes, conferir na listagem se o nome tem outro id e fazer o backup dele.
- `400 not found` conta como removido. Validar rodando o DELETE de novo nos mesmos nomes: todos têm que voltar `not found`, porque a listagem fica em cache.
- No escopo `prd-inactive`, o banco de prd é só leitura: entregar o `UPDATE` ao usuário.
- Usado na PRD-182498 (72 removidos, 2026-12-14).

## Armadilhas

- `GET /{template_id}` em massa dá `403` depois de ~230 chamadas; o script valida sempre pela listagem paginada da WABA.
- O worker de prd loga muitos `ERROR` do `EnvioWhatsappAtivoWorker` com telefone de cliente: filtrar só as mensagens da remoção.
- `DELETE` repetido na Meta volta `400` subcode `2593002` (not found): é sucesso idempotente.
- **App do token desativado (visto em 2026-12-14):** a listagem voltou `400` code 200, subcode `5258004`, "API access deactivated. To reactivate, go to the My Apps page to unarchive it." O app dono do `TESTE_META_API_KEY` foi arquivado no developers.facebook.com. O script passa para a listagem da Sunshine (atrasa minutos depois de um DELETE: validar a remoção pelos logs do worker). Testar o token do worker com um lote de 1 antes do resto.
- **Worker também sem acesso (2026-12-14):** o token do worker de dev é do mesmo app desativado. Com o erro, o consumer dá nack sem backoff (cerca de 2 tentativas por segundo). Sempre publicar 1 de teste e olhar o log em até 2 minutos. Se der `5258004`, parar e descartar com `gcloud pubsub subscriptions seek <sub> --project <proj> --time=<agora>`.
