---
name: alerta-mr-autor-gitlab-duo
description: "Por que o alerta de Novo MR no Google Chat sai com Autor: GitLab Duo (e duplicado): o GitLab reenvia o evento de 'ready' em nome do Duo e o webhook-gitlab usa o autor do evento, não o do MR"
metadata:
  type: reference
tags:
  - webhook-gitlab
  - gitlab-duo
  - armadilha
---

# Alerta de Novo MR com "Autor: GitLab Duo"

**Sintoma** (visto em 2026-12-10, espaço "Engenharia Canais - MRs"): o card "🚀 Novo Merge Request Aberto" sai com `Autor: GitLab Duo`, e na mesma thread chega um segundo card igual com o autor real.

**Causa**: quando o MR é marcado como ready (ou aberto já pronto), o GitLab pede revisão automática ao `@GitLabDuo` e dispara **dois** eventos `merge_request` `action=update` com os mesmos `changes` (`draft: true→false`, `reviewers`, `title`), com ~50 ms de diferença: um com `user` = autor e outro com `user` = **GitLab Duo**. O `webhook-gitlab` (`src/controllers/webhook.controller.ts`, `handleMergeRequest`) trata os dois como "marcado como READY" e usa `payload.user.name` (quem gerou o evento, não o dono do MR) como autor. O que chegar primeiro abre a thread, por isso às vezes o card principal é o do Duo. O filtro de bots (`ignoredBotAuthors`) só vale para comentários (`note`), não para eventos de MR.

**Quando começou**: o código do autor não muda desde abril/2026. Nos "Recent events" do hook do central-disparos (projeto 87312192, hook 91044371, só ~7 dias de histórico), até 2026-12-04 de manhã o evento do Duo trazia só `reviewers`; a partir de **2026-12-04 ~19:25 UTC** passou a trazer também o `draft`. Nos logs do Cloud Run (`atendimento-canais-prd`, serviço `webhook-gitlab`), os alertas duplicados por thread passam de 0–2/dia para ~8/dia a partir de 2026-11-27 e 25–57/dia a partir de 2026-12-07. Mudança do lado do GitLab.com (Duo Code Review automático), não deploy nosso.

**Como investigar de novo**: `glab api "projects/<id>/hooks/<hook>/events?per_page=20&page=N"` (per_page máximo 20) mostra `request_data.user.name` e `request_data.changes` de cada envio; nos logs, procurar `"marcado como READY"` / `"Novo PR Aberto"` e agrupar pelo `Thread: mr-<projeto>-<iid>`.

**Correção**: MR !25 (`fix/ignore-bot-mr-events`, https://gitlab.com/ctbz/experts/atendimento-canais/webhook-gitlab/-/merge_requests/25) aplica o filtro de bots (`IGNORED_BOT_AUTHORS`) também aos eventos `merge_request`. Validado em dev em 2026-12-10 (revisão `webhook-gitlab-00024-h4k`): Duo e Security Bot voltam `ignored`, pessoa volta `ok`. Melhoria possível depois: usar o autor do MR (`object_attributes.author_id` → nome via API) em vez de quem gerou o evento.

**Testar em dev**: o deploy de dev da pipeline (`cloudrun-deploy-dev`) é **manual**. O `GITLAB_SECRET_TOKEN` de dev não é legível pelo usuário no Secret Manager; usar o `GITLAB_SECRET_TOKEN_DEV` de `docs/bruno/.env`. Para não postar em sala real, mandar `chat_url` de um espaço inexistente (ex: `spaces/TESTE-INEXISTENTE`): o serviço processa e loga, e só o envio ao Chat falha com 400. URL de dev: `https://webhook-gitlab-vl3ajw2yiq-uc.a.run.app`.
