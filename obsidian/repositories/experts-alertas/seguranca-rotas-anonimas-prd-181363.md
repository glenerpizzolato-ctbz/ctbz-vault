---
name: seguranca-rotas-anonimas-prd-181363
description: "experts-alertas: rotas públicas sem auth e erro 500 que devolve o AxiosError com tokens do Google Chat (PRD-181363), com quem chama cada rota, tráfego real e armadilhas da correção"
metadata:
  type: project
tags:
  - experts-alertas
  - seguranca
  - farol
jira: PRD-181363
---

# experts-alertas: rotas anônimas e vazamento de tokens (PRD-181363)

Levantado em 2026-12-08.

- **Clone local desatualizado**: `~/repositories/experts-alertas` aponta para o Bitbucket antigo (`master` @ `01c39b3`); o repositório vivo é o GitLab `ctbz/experts/backend/experts-alertas` (`9402d7a`, com pipeline GitLab e `npm run test:coverage`). Trocar o remote/reclonar antes de abrir worktree.
- **Deploy real**: pelo repositório `pipeline` (`custom/ctbz/experts/backend/experts-alertas{,.dev,.prd}.yml`), com `ALLOW_UNAUTHENTICATED: true`, `INGRESS: all` e a SA padrão do Compute. O `bitbucket-pipelines.yml` é legado.
- **Tráfego em prd (30 dias)**: 49 chamadas, todas `POST /v1/feedback-hub-alerts` (axios), 1 delas com 500. `/v1/google-alerts` e `/v1/applicaton-alerts` sem chamadas. Em dev, só varredura do Farol.
- **Chamadores**: `experts-service` e `experts-twilio` (feedback-hub). O canal de Monitoring `Google Chat Experts Alerts` (prd) aponta para `/v1/google-alerts`, mas o mesmo espaço "Alertas - GCP Experts" (`AAAA22umHGg`) já recebe alertas pela function `stackdriver-webhook` de `contabilizei-tools-production`, então a rota é redundante.
- **Armadilha da rotação**: o `key` dos incoming webhooks do Google Chat é a chave pública fixa do Google (igual em todo webhook), não um segredo rotacionável; rotacionar = recriar o webhook no espaço (token novo). Recriar o webhook do espaço GCP pode derrubar a `stackdriver-webhook` se ela usar o mesmo webhook.
- **Vazamento possível já ocorrido**: o `experts-service` loga o `AxiosError` da chamada com `%o`; no 500, a resposta (com `config.params.token`) pode estar nos logs dele.

Relacionadas: [[dependencias-experts-alertas]].

## Implementação (2026-12-08)

- MRs: experts-alertas !1 (500 genérico, independente) e !2 (validação zod, `/application-alerts` com alias, rate limit; corrente sobre o !1), experts-service !154 (ID token em `X-Serverless-Authorization` via `getServerlessAuthHeaders`), pipeline !3815 (`ALLOW_UNAUTHENTICATED: false`, segue a iniciativa 172063 de tirar `allUsers`), experts-bruno !12.
- Ordem de deploy: !1 → !154 em prd + `roles/run.invoker` para a identidade dos pods do experts-service (GKE `experts`) → !3815 → recriar webhooks dos espaços → apagar o canal de Monitoring de `/v1/google-alerts`.
- O `experts-twilio` está arquivado (`ctbz/experts/arquivo`) e sem deploy: fica fora.
- Armadilha no experts-service: `src/api/banco-central/banco-central.api.spec.ts` faz `vi.mock('axios')` sem `create`, então qualquer interceptor aplicado na construção do client quebra o boot do app nesse spec; por isso o token é pedido por chamada (header no `post`), não por interceptor.

## Validação do primeiro deploy pelo GitLab (2026-12-08)

- `1.0.53` subiu em dev (`00024-2gt`) e prd (`00035-7n2`) pela pipeline #3171246887, em gen2/512Mi (depois do pipeline!3819), com tokens via Secret Manager. Um único serviço por ambiente. Sub-task de teste: PRD-181753.
- **Resquício em prd**: tag de tráfego `homolog` → revisão `experts-alertas-00034-cep` (2024-03-08, deploy do Bitbucket, gen1), pública em `https://homolog---experts-alertas-gky3vljvwq-uc.a.run.app` com o código antigo (sem validação, 500 vazando token) e tokens do Google Chat em texto puro no env. Contorna os fixes e, enquanto existir, também o fim do `allUsers`. Remover com `gcloud run services update-traffic experts-alertas --project contabilizei-experts-prd --region us-central1 --remove-tags homolog`.
- Revisões antigas com tokens em texto puro: 34 em prd e 16 em dev (apagar, mantendo a revisão no ar). O `bitbucket-pipelines.yml` ainda está no repo (deploy com `--set-env-vars` dos tokens).
- Cuidado ao testar a URL `homolog`: `POST {}` em `/v1/feedback-hub-alerts` responde 200 e posta um alerta vazio no espaço real de feedbacks.

## E2E depois do merge de todos os MRs (2026-12-08, rodada 2)

Suíte completa (A–E) e resultados no PRD-181753.

- **O !3815 não vale sozinho**: o `templates/run.yml` do `pipeline` só passa `--no-allow-unauthenticated` no próximo deploy do experts-alertas; o merge não mexe no IAM. Esse redeploy só pode sair **depois** do `roles/run.invoker` para a identidade do experts-service, senão o Feedback Hub perde os alertas (403, o feedback continua sendo criado).
- **Identidade dos pods do experts-service** (achada nos audit logs de Cloud SQL/Pub/Sub, sem VPN): dev `vaultexpertsservice-1789988090@contabilizei-dev-01.iam.gserviceaccount.com`, prd `vaultexpertsservice-1789988112@contabilizei-prod-01.iam.gserviceaccount.com`.
- **Logs do experts-service no GKE**: projeto `contabilizei-prod-01`/`contabilizei-dev-01`, `resource.labels.namespace_name` = `experts-prd`/`experts-dev` (não `experts`), container `experts-service`.
- **Vazamento histórico**: não houve. Em 30 dias, 49 envios e 1 falha (23/11); o `%o` antigo logou o `config` da chamada, mas não o corpo da resposta (onde estaria o token).
- **Forçar o 500 de verdade**: o limite de mensagem não serve mais (400 antes). Disparar 2 posts válidos em menos de 1s no mesmo espaço faz o Google Chat responder 429 → 500 `internal_error`, bom para provar o log sem segredo.
- **Rate limit sem spam**: mandar body inválido (`{}`), já que o limiter roda antes da validação. A chave sai como o IP real (spoof de `X-Forwarded-For` ignorado).
- **Bugs achados no E2E**: JSON malformado devolve o HTML do Express com stack trace (`/home/bun/app/build/index.js`); `Retry-After` do 429 sai vazio porque a imagem roda em **Bun** (o `setHeader` com número; no Node dos testes vem `60`).
- **Testar o Feedback Hub ponta a ponta em dev sem Kong**: publicar `{"id":"<id de feedback_hub do dev>"}` em `experts-service.p2p.feedback-hub.create-jira-issue` (`contabilizei-experts-dev`); cria issue no Jira de experimentos e posta no "sandbox webhooks".

## Acesso fechado (2026-12-08, rodada 3)

- 1.0.54 (dev `00025-mhh`, prd `00036-z6m`) subiu sem `allUsers`. O `run.invoker` do experts-service foi dado **no projeto** (`contabilizei-experts-*`), não no serviço: a policy do serviço fica vazia e mesmo assim o chamador passa.
- Sem token → 403 nas 4 rotas e nas duas URLs (`…<número>.us-central1.run.app` e `…-gky3vljvwq/uzyfdfmsca-uc.a.run.app`); token forjado → 401 (bloqueio no front do Cloud Run, sem revisão no log).
- **A tag `homolog` passou a dar 403**: o IAM do serviço vale para todas as tags. O risco que sobra dela é só o dado em repouso (tokens em texto puro na revisão).
- Para testar com o próprio usuário: `gcloud auth print-identity-token` em `Authorization: Bearer`. Em prd funciona pela `roles/run.developer` (inclui `run.routes.invoke`), mesmo sem `run.invoker`.
- Feedback Hub com o acesso fechado em dev: GSEXPS-1425 (200). Em prd, esperar o primeiro feedback real (`httpRequest.userAgent:"axios"` na `00036`).
- **Consumidores depois do fechamento (19:50Z de 2026-12-08)**: nenhum 401/403 de chamador real em dev e prd; todos os erros desde 19:20Z vieram dos testes. O único consumidor que vai tomar 403 é o canal do Monitoring `Google Chat Experts Alerts` (prd, `webhook_tokenauth`, `notificationChannels/3534056397670316819` → `/v1/google-alerts`), que não manda OIDC. Ele está em 8 políticas (5 ativas: `[NFS]` memória > 80%, `[NFS]` Jira inelegível preso com 400, `[NFS]` estouro de heap do V8, `[CASHFLOW]` latência de Transactions, `EMISSOR Massivo - ERRORS`), e todas também notificam o mesmo espaço pela `stackdriver-webhook` de `contabilizei-tools-production`, então nenhum alerta se perde. Não disparou nos últimos 30 dias. Ação: tirar o canal das políticas e apagá-lo.
- **Origem das 8 políticas do canal `3534056397670316819`**: 2 no Terraform do `experts-nfs` (`terraform/prd/monitoring.tf`, memória > 80% e heap OOM, desde 2026-08-03), que referencia o canal **por ID** em `terraform/prd/variables.tf` (`alert_notification_channels`). As outras 6 foram criadas à mão no console em 2023 (experts-nfs, experts-contabil, emissor-whatsapp e emissor-whatsapp-massivo; 3 desativadas). Quem dispara é o próprio Cloud Monitoring, pelas métricas e logs desses serviços. **Apagar o canal só pelo console quebra o próximo `terraform apply` do experts-nfs**: tirar primeiro o ID da variável (MR no experts-nfs) e depois tirar o canal das 6 manuais e apagá-lo.
- **Canal removido (2026-12-09)**: MR experts-nfs!346 tirou o ID de `alert_notification_channels` (mergeado e já refletido nas 2 políticas do Terraform). As 6 políticas do console foram atualizadas com `gcloud alpha monitoring policies update <policy> --remove-notification-channels=<canal>` e o canal `3534056397670316819` foi apagado (`gcloud beta monitoring channels delete`). As 8 políticas seguem só com o `9652930883529236645` (`stackdriver-webhook`), e nenhuma das 32 políticas do projeto referencia o canal apagado. O Terraform do experts-nfs roda no job `deploy-prd` (não no `service-account-prd`); o plan dele na pipeline #3175456035 não teve diff nas 2 `google_monitoring_alert_policy` (só o `google_cloud_run_v2_service` da imagem nova). O dev não tem `storage.objects.list` no bucket `ctbz-terraform-state`, então o plan de prd só roda na pipeline.
- **1.0.55 (MR !3)**: A5 (`400 invalid_json`) e D4 (`Retry-After` em segundos) validados em dev e prd em 2026-12-08; regressão completa ok (rodada 4 no PRD-181753).
- **Decisão (2026-12-08)**: B7 (apagar revisões antigas/tag `homolog`) e B8 (recriar webhooks) **não** serão feitos, porque o espaço tem outros consumidores do mesmo webhook. B9 (remover `bitbucket-pipelines.yml`) no MR !4 (PRD-181803).
- **Achado do Farol `fd:d6858b62…` (2026-12-11)**: "destino (space) e campos do payload vindos do body sem validação em runtime" (P2, Confiança no cliente, CWE-602) continuava `Novo`/`Sem varredura`, mas já está corrigido na `master` desde o !2 (2026-12-08): `applicationAlertSchema` (zod, `space` em `z.enum(SPACES)`, `source`/`message` com tamanho) aplicado por `validateBody` em `src/router/v1.ts`, e o chamador agora só passa pelo IAM do Cloud Run. O space continuar vindo do body é por desenho (um serviço de alertas para vários espaços). Fechar pela Linha do tempo como `Resolvido` citando o PRD-181363.
