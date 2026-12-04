---
name: deploy-dev-e-prd
description: "Como subir o atendimento-zendesk em dev (via branch develop, pipeline manual com DEPLOY=true) e em prd; a doc oficial fica no README do repo"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - deploy
---

# Deploy do atendimento-zendesk em dev e prd

A doc oficial fica no `README.md` do repositório, seção "Fluxo de branches e deploy (GitLab)" (subseções "Subir em dev", "Subir em produção" e "Subir só alguns serviços"). O `.context/workflows/development-workflows.md` ainda fala de Bitbucket e está desatualizado.

## Dev

- Existe **um único ambiente de dev** para os 15 serviços (web e 14 workers), e ele sobe **só da branch `develop`**. Subir de outra branch sobrescreve o que outra pessoa está testando.
- **Nunca rodar os jobs de dev (`service-account-dev`, `migrations-run-dev`, `helm-deploy-gke-dev`) na pipeline da `master`** gerada pelo merge: ela é só para prd. A regra está no `AGENTS.md` do repositório (seção "Deploy Rules"), referenciada no `CLAUDE.md`, para os agentes seguirem.
- A `develop` nunca vai para a `master`: o MR para a `master` é sempre da sua branch.
- Passo a passo:
  1. Mergear a sua branch na `develop`: `git switch develop && git pull && git merge <sua-branch> && git push`.
  2. Push na `develop` não dispara pipeline. Em **Build → Pipelines → Run pipeline**, escolher a `develop` com a variável `DEPLOY` = `true`.
  3. Rodar os jobs manuais nesta ordem: `service-account-dev`, `migrations-run-dev` e `helm-deploy-gke-dev`.
     - O `migrations-run-dev` logo depois do `service-account-dev` pode falhar com `invalid_grant: Invalid JWT Signature` (chave recém-criada ainda não propagou); dar retry, de preferência depois de ~1 minuto. Visto em 04/12/2026: o retry 26 s depois já passou.
- Para subir só alguns serviços, clicar no **nome** do job `helm-deploy-gke-dev` (o ▶ do desenho roda sem variável e sobe os 15) e preencher `GKE_SERVICES_ONLY` com nomes do ambiente, ex: `atendimento-zendesk-dev` (o web, que serve as rotas de bots). Nome com sufixo `-prd` no job de dev falha antes de mexer em qualquer serviço.

## Prd

Na pipeline da `master` gerada pelo merge, rodar `service-account-prd`, `migrations-run-prd` (se der `invalid_grant: Invalid JWT Signature`, esperar 1 minuto e dar retry) e `helm-deploy-gke-prd`. Nunca rodar `migrations-rollback-*`.

Para conferir depois onde o deploy foi parar e a saúde do serviço, ver [[deploy-saude-pos-deploy]].

## Armadilha: rebase da feature pela develop

Para testar em dev, a feature é mergeada **na** `develop`, nunca rebaseada **sobre** ela. Rebasear a feature pela `develop` traz para o MR os mais de 130 commits da `develop` (aconteceu no !176, PRD-174256, em 2026-11-04). Para desfazer numa worktree, onde a `master` está em uso no checkout principal e o `git switch master` falha, não é preciso trocar de branch: `git rebase --onto origin/master <último commit da develop> <branch>` replanta só os commits da feature. Depois, `git push --force-with-lease=<branch>:<sha antigo>`.

## Armadilha: `painel-assessor-migrations-<env>` verde sem aplicar nada (02/12/2026)

O job do `painel_assessor` (definido no componente `ctbz/devops/recursos/pipeline`, `custom/ctbz/atendimento/geral/atendimento-zendesk.yml`, variável `PAINEL_ASSESSOR_MIGRATION_SCRIPT`) começa com `if [ -z "$DATABASE_URL_PAINEL_ASSESSOR" ]; then echo '... migrations puladas'; exit 0; fi`. Em 02/12/2026 essa variável **não existia** nas variáveis de CI do projeto (nem dev nem prd), então o job termina `success` e não roda o `node-pg-migrate`. Conferir sempre o log: a linha `painel_assessor: DATABASE_URL_PAINEL_ASSESSOR ausente, migrations puladas` quer dizer que nada foi aplicado. Visto ao subir a `dim_empresa_plataforma` (PRD-180584): a tabela não foi criada em dev pelo job. Saídas: cadastrar `DATABASE_URL_PAINEL_ASSESSOR` (masked, por ambiente) no CI do projeto, ou rodar `pnpm painel-assessor:migrate` com a URL do ambiente (proxy `sql_crm_dev`, porta 5434, credencial do painel).

**Atualização (03/12/2026):** em prd o job já aplica de verdade. Na pipeline da master das 17:33 UTC, o `painel-assessor-migrations-prd` aplicou a `1796243282926_certificado-dim-empresa-plataforma` (log com `Aguardando o lock de migrations` e `MIGRATION ... (UP)`). Em dev, conferir o log de novo antes de confiar.

### Aplicar a migration do painel à mão (feito em dev, 02/12/2026)

- Conexão `dev_crm_painel_assessor` (DBeaver → `dbeaver-to-pgservice DEV`): usuário `atendimento-zendesk`, membro de `cloudsqlsuperuser`, host `localhost:5434` (proxy `sql_crm_dev`). As tabelas são do role `painel_assessor_app`: a migration tem que rodar como ele, senão a tabela nasce com outro dono e o swap da carga (`RENAME`) quebra.
- Passos: `GRANT painel_assessor_app TO "atendimento-zendesk" WITH SET TRUE`; `DATABASE_URL_PAINEL_ASSESSOR='postgresql://atendimento-zendesk@localhost:5434/painel_assessor?sslmode=disable&options=-c%20role%3Dpainel_assessor_app' node painel-assessor/migrar.mjs` (a senha vem do `~/.pgpass`; com `127.0.0.1` no host o `.pgpass` não casa e dá `auth_failed`); `REVOKE painel_assessor_app FROM "atendimento-zendesk"`. Depois, o auto-grant ([[auto-grant-atendimento-canais]]) com `v_grantee := current_user` dá leitura e escrita em tudo.
- Prd: a conexão `prd_crm_painel_assessor` (porta 5444, proxy `sql_crm_prd`) usa o usuário IAM do Glener, sem role nenhum e sem SELECT nas tabelas em 02/12/2026; a `dim_empresa_plataforma` já existia lá. O auto-grant de prd (só SELECT) fica para o usuário rodar.

### O que liga a carga da `dim_empresa_plataforma` (validado em dev, 02/12/2026)

- **Só a flag** `APP_MODULES_PAINEL_SYNC_DIM_EMPRESA_PLATAFORMA: "true"` no configmap do `atz-worker-painel-sync-<env>`. O schema de env é `.partial()`: sem a variável o app sobe e a flag vale `false`, e o manifesto sai do grupo diário (o `VerificarLeituraOrigensService` não lista `sql:dim_empresa_plataforma`).
- **A URL do banco já existe** no worker (`DATABASE_URL_PAINEL_ASSESSOR: gcp:secretmanager:...` nos configmaps `atz-worker-painel-sync-dev/prd`, com permissão no `vault-roleset`). A variável de CI de mesmo nome só serve ao job de migration.
- **A SA do worker lê a `Empresa`**: o pod loga `Leitura OK: contabilizei-dataflow.dw_contabilizeiapp.Empresa` ao subir. O acesso vem de papel no **dataset** `dw_contabilizeiapp` inteiro (SAs `vaultatzworkerpaine-1792012327@contabilizei-dev-01` e `vaultatzworkerpaine-1792012411@contabilizei-prod-01`, visto com `bq show --format=prettyjson contabilizei-dataflow:dw_contabilizeiapp` em 03/12/2026), então qualquer tabela nova do dataset (ex: `Configuracao`, do !286) já é legível, salvo policy tag na coluna (`bq show --schema`). Desde 03/12/2026 a flag está ligada em dev **e** prd: mudar a query do manifesto muda a leitura do BigQuery já no deploy.
- **Reiniciar o pod** depois do merge do configmap (sem reloader, a env só vale num pod novo). O job do k8s-configmap só faz `kubectl apply`. Sem VPN: rodar uma **pipeline nova** da `develop` com `DEPLOY=true`; a tag da imagem leva o número da pipeline (ex: `0.580.109-33f65035-dev`), então o `helm upgrade` muda o Deployment e os pods sobem lendo o ConfigMap novo. Dar retry só no `helm-deploy-gke-dev` da mesma pipeline não reinicia (mesma tag). Com VPN: `kubectl -n crm-dev rollout restart deployment/atz-worker-painel-sync-dev`.
- **Variável na pipeline não chega ao pod**: o `gke-deployer` passa ao Helm só imagem, recursos, probes, proxy do Cloud SQL e `deployment.volumes.configmap.enabled=true`; o env dos pods vem só do ConfigMap do k8s-configmap.
- **Primeira carga**: sem linha no `sync_control`, carrega na primeira rodada do diário (cron a cada 30 min) com a `Empresa` parada há 60 min; a `Empresa` é recriada várias vezes ao dia (`bq show ... lastModifiedTime`).

## Custo da carga da `dim_empresa_plataforma` (medido em dev, 02/12/2026)

- A carga de 178.054 linhas levou 4,7 s no worker: 1,9 s esperando o BigQuery, 1,3 s de COPY e 1,5 s de índices, ANALYZE e COMMIT. Para comparar, a `cliente_resumo` leva ~30 s.
- No BigQuery, a query lê ~20 MB da `contabilizei-dataflow.dw_contabilizeiapp.Empresa` (dry run).
- Ela entra no grupo `diario` (cron a cada 30 min), mas só recarrega quando a `Empresa` muda e fica 60 min sem mudar. Ciclos sem mudança custam ~1 s. Em dev, o grupo inteiro leva de 20 s a 5 min e às vezes 10 min, por causa das outras tabelas.
- Os logs ficam em `jsonPayload.message`, não em `textPayload`. Filtro: `resource.labels.namespace_name="crm-dev" jsonPayload.message:"duracaoSegundos"`.
