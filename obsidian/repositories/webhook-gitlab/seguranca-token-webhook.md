---
name: seguranca-token-webhook
description: "Como o webhook-gitlab valida o X-Gitlab-Token no /webhook e no /reminder, onde o GITLAB_SECRET_TOKEN vem em dev/prd e o achado fail-open do Farol (PRD-181366)"
metadata:
  type: reference
tags:
  - webhook-gitlab
  - seguranca
---

# Token do webhook (X-Gitlab-Token)

- `/webhook` e `/v2/webhook` passam pelo `WebhookController.isValidToken` (`src/controllers/webhook.controller.ts`), que até o PRD-181366 era fail-open: `!this.secretToken || token === this.secretToken` (sem secret configurado, aceita tudo; comparação não constante).
- `/reminder` e `/reminder/needs-attention` sempre foram fail-closed com `safeEqual` (sha256 + `timingSafeEqual`). Com o PRD-181366 (MR !23), o `safeEqual` foi para `src/utils/safe-equal.ts` e os dois controllers fazem igual: primeiro `if (!this.secretToken)` → `unauthorized` com `logger.error('GITLAB_SECRET_TOKEN não configurado…')` (também logado ao criar o controller), depois `safeEqual(header, secret)` → `unauthorized` com `logger.warn('Token Inválido…')`.
- No Node, um header repetido chega como uma string unida por vírgula (`'a, a'`), não como array (só o `set-cookie` vira array); os testes de header repetido usam essa forma.
- O `server.ts` converte `status: 'unauthorized'` em HTTP 401 nas duas rotas.
- Em 2026-12-08, o Cloud Run `webhook-gitlab` tinha `GITLAB_SECRET_TOKEN` vindo do Secret Manager (`latest`) tanto em `atendimento-canais-dev` quanto em `atendimento-canais-prd`, e prd não teve nenhum 401 em 14 dias: todos os webhooks do GitLab que chamam o serviço já mandam o token. Ou seja, tornar o `/webhook` fail-closed não muda o comportamento em prd enquanto o secret estiver montado.
- O `threadKey` (`mr-<project.id>-<iid>`) era concatenado sem encoding na URL do Google Chat em `google-chat.service.ts` (achado do Farol `fd:643470b828e0…`, P2, severidade baixa). Corrigido no mesmo MR !23 do PRD-181366 (commit `b7f0247`, `encodeURIComponent(threadKey)`); em 2026-12-09 o Farol ainda mostrava `Novo` / `Sem varredura`. A segunda sugestão do Farol (validar que `project.id`/`iid` são numéricos) não foi feita: com o encoding ela deixa de ser necessária.
- Conferir: `gcloud run services describe webhook-gitlab --region us-central1 --project atendimento-canais-prd --format='json(spec.template.spec.containers[0].env)'` e logs com `httpRequest.status=401` no mesmo projeto.

Card: PRD-181366 (duplicado arquivado: PRD-180154).

No Farol, o mesmo problema também aparece como achado P2 separado (`fd:4f3674439f3a…`, "O token do webhook é comparado com === em tempo não constante…", A07/CWE-287, severidade baixa, atribuído ao Glener). Em 2026-12-09 ele seguia `Novo` / `Sem varredura`, mas a correção já estava na `master` (MR !23 do PRD-181366): basta marcar como resolvido citando o MR ou esperar a próxima varredura.

## Validar em prd depois de um deploy

- O próprio `webhook-gitlab` (project id 81416481) manda eventos ao serviço, mas por hook de **grupo**: `projects/:id/hooks` volta vazio e o `groups/:id/hooks` dá 403 para Developer/Maintainer de projeto. Os projetos que mais chamam aparecem no log pelo `Thread: mr-<project_id>-<iid>`.
- Teste usado no PRD-181366 (08/12/2026, revisão `webhook-gitlab-00011-s42`): branch com commit vazio, `git push -o ci.skip`, MR **fora de draft** (draft é ignorado e não notifica), conferir no Cloud Logging de `atendimento-canais-prd` o `POST 200` + `🚀 MR #N Novo PR Aberto` + `Notificação (mr_open) enviada com sucesso!`, depois fechar o MR (gera o `✅ MR #N close`) e apagar a branch. O card aparece de verdade na sala do Google Chat do time.
