---
name: rastrear-emissao-por-ticket
description: Como descobrir, pelos logs e pelo banco do experts-nfs, quais tickets tiveram emissão com erro numa janela e o que aconteceu depois com cada um
metadata:
  type: reference
tags: [experts-nfs, incidente, logs, emissao]
---

# Rastrear emissão por ticket no experts-nfs

Serve para medir o impacto de um incidente ticket a ticket. Foi usado no incidente de 2026-12-17, o [[experts-nfs-sem-banco-egress-2026-12-17]] (IP-4632).

## Quais tickets tentaram emitir

O log de request não traz o ticket. Quem traz é o `EmitirUsecase`, que grava `claimed duplicate emission guard for origemId <id>` com `origem`, `origemId` (o ticket do Zendesk) e `cnpjEmissor`. Quando a emissão falha, ele também grava `released duplicate emission guard`. Então:

- `claimed` seguido de `released` = a tentativa falhou.
- `claimed` sem `released` = a nota seguiu para a prefeitura.

```sh
gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="experts-nfs" AND timestamp>="<ini>" AND timestamp<="<fim>" AND jsonPayload.message:"duplicate emission guard"' --project contabilizei-experts-prd --format=json
```

As origens que aparecem são `AIDA`, `COPILOT_ACTIONS` (`zendesk-agents`) e `WHATSAPP_IA_V3`. A `WHATSAPP_IA_V3` chega **sem user-agent**, então some de qualquer contagem por chamador feita pelo `httpRequest.userAgent`. Em 2026-12-17, ela escondeu 3 tickets da primeira contagem.

## O que aconteceu depois

No banco (`prd_experts_experts_nfs`), a tabela `nota_fiscal` tem `origem_id` (o ticket), `origem`, `status` (`EMITIDA`, `CANCELADA`, `ERRO_PREF`…), `numero` e `"createdAt"` (em UTC, sem fuso: subtrair 3 h para BRT).

- Cruzar por `origem_id` mostra se o mesmo ticket emitiu depois, inclusive por outro canal: muitas vezes o agente refaz pelo Copilot, com o mesmo `origem_id`.
- Cruzar por `"cnpjEmissor"` mostra notas da empresa em outro ticket.
- O que foi emitido à mão na plataforma não passa pelo experts-nfs: ticket sem nota aqui precisa ser confirmado com o atendimento.

## Cancelamento

O `CancelarNotaUsecase` loga `Iniciando fluxo de cancelamento de nota para id=<id>`. O 400 do facade traz o motivo em `response.rawResponse`. Um `NotaFiscalJaCanceladaException` indica que uma tentativa anterior cancelou na plataforma, mesmo tendo dado erro ao gravar no experts-nfs. A tabela `nota_cancelada` (`"idNota"`) mostra se o histórico ficou gravado.

## Emitido direto na plataforma

O que o agente ou o cliente emite pela plataforma não passa pelo experts-nfs, mas aparece na listagem de notas da plataforma, que o próprio experts-nfs expõe (só leitura):

```sh
TOK=$(gcloud auth print-identity-token)
curl -H "Authorization: Bearer $TOK" "https://experts-nfs-754947058455.us-central1.run.app/v3/notas-fiscais/plataforma/<cnpj>?start_month=12&start_year=2026&end_month=12&end_year=2026"
```

Ela chama direto o Cloud Run de prd, com o identity token do `gcloud`; não precisa de token do SSO nem de Kong. Na coleção do Bruno do experts-nfs, a requisição é `v3/nota-fiscal/plataforma/get-list-by-cnpj`. Cada nota traz `numero`, `dataEmissao` (texto `dd/MM/yyyy HH:mm:ss`, BRT), `situacaoNota.id`, `importada` e `logAlteracoes` (HTML com autor e "Origem"). As origens que aparecem: `Plataforma (Guardião)`, `Plataforma (Cliente)`, `Guardião - Copilot Actions`, `Cliente - Whatsapp/Chat - AIDA` e `Cliente - WhatsApp - IA V3`.

O `logAlteracoes` traz o e-mail ou o telefone de quem emitiu: não levar para Jira nem para outro lugar compartilhado.

A alternativa direta na plataforma (`plataforma-importacao-notas-worker/notafiscal/listar-resumidas` no experts-bruno) pede o `sso_token_nfs_worker_prd`, que não fica salvo no `.env`.

Em 2026-12-17, a listagem mostrou que 7 dos 9 tickets "sem nota no experts-nfs" tinham sido emitidos pela plataforma, a maioria pelo agente ainda durante o incidente.

Automatizado na skill `find-company-nfse` (`~/ctbz-vault/skills/notas-fiscais/find-company-nfse/`), que lista as duas fontes e cruza: `nfse.py --ticket <id> --dia AAAA-MM-DD`.
