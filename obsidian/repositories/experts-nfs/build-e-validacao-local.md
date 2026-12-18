---
name: experts-nfs-build-e-validacao-local
description: "Como instalar as dependências, buildar a imagem Docker e validar o Prisma contra o banco de dev no experts-nfs"
metadata:
  type: reference
tags:
  - experts-nfs
---

# experts-nfs: build e validação local

- **Dependências**: o pacote privado `@contabilizei-private/*` vem do Artifact Registry (`us-central1-npm.pkg.dev/contabilizei-tools-production/npm/`) e o `.npmrc` do repo não traz token. Usar o pnpm da Dockerfile (`npx -y pnpm@10.12.4`), porque o pnpm global mais novo volta 403 nesse registro, e passar um token temporário por um userconfig fora do repo: `echo "//us-central1-npm.pkg.dev/contabilizei-tools-production/npm/:_authToken=$(gcloud auth print-access-token)" > <tmp>; CI=true NPM_CONFIG_USERCONFIG=<tmp> npx -y pnpm@10.12.4 install --frozen-lockfile; rm <tmp>`. ⚠️ Rodar `pnpm install` **sem** o token apaga o `node_modules` (com `CI=true` ele purga sem perguntar) e depois falha com 401, deixando o repo sem dependências: sempre com o userconfig acima. Com o `node_modules` desatualizado (ex: numa worktree), os testes e o typecheck quebram com `Cannot find package '@contabilizei-private/br-utils'` e `testcontainers`.
- **Build da imagem**: o `docker build` também precisa do token. Copiar o contexto para uma pasta temporária, acrescentar o `_authToken` ao `.npmrc` da cópia e buildar dela. O `COPY . .` guarda o `.npmrc` numa camada (o `rm .npmrc` vem num RUN depois), então apagar a imagem e o cache (`docker rmi …; docker builder prune -f`) ao terminar.
- **Validar o Prisma em dev**: subir `sql_exp_dev` (porta **5435**; o `DATABASE_URL` de dev comentado no `.env` aponta para a 5436, então trocar a porta) e rodar a imagem com `--network host -e DATABASE_URL=…`, executando `npx prisma migrate status` e uma consulta pelo `PrismaClient`. O Prisma 5.22 funciona no Node 24 (`node:24-alpine`, engine `linux-musl-openssl-3.0.x`), validado em 2026-11-19 (MR !335).

## Terraform (`terraform/{dev,prd}`)

- O `terraform apply` roda dentro dos jobs `deploy-dev`/`deploy-prd` da pipeline da `master` (não no `service-account-*`). Para conferir o plan de prd depois de um merge, ler o log do `deploy-prd` (`Plan:` e `Apply complete!`).
- O state fica em `gs://ctbz-terraform-state/experts-nfs/production`; o dev não tem `storage.objects.list` no bucket, então o `terraform plan` de prd não roda localmente. Localmente, só `terraform fmt -check` e `terraform init -backend=false && terraform validate`.
- As políticas de alerta (`terraform/prd/monitoring.tf`) referenciam os canais de notificação **por ID** (`alert_notification_channels` em `variables.tf`): para apagar um canal, tirar o ID da variável e aplicar antes. Hoje só o `9652930883529236645` (`stackdriver-webhook`); o `3534056397670316819` foi apagado em 2026-12-09 (MR !346).

## Testar o boot sem banco (IP-4632, 2026-12-18)

- Desde o !357, o `DatabaseModule` tenta o `$connect()` 5 vezes (backoff de 1, 2, 4 e 8s) e derruba o boot se não conectar. A porta não abre, e o startup probe TCP 8080 do Cloud Run (janela de 240s) não manda tráfego para a revisão.
- Local: build da branch (`npm run build`), Postgres descartável (`docker run … -p 55432:5432 postgres:16` + `prisma migrate deploy`) e `ENV=dev DATABASE_URL=… REDIS_HOST=localhost PORT=<porta> node --env-file=.env dist/index.js`. Para o banco "voltar" no meio das tentativas, apontar para outra porta e abrir com `socat TCP-LISTEN:<porta>,fork TCP:localhost:55432` alguns segundos depois. Com `ENV=local` (`pino-pretty`), a última linha (`Giving up…`) se perde no crash; com `ENV=dev` (JSON do GCP), não.
- No Cloud Run dev, o `gcloud run services update` (inclusive `--no-traffic`) e o `docker pull` da imagem são recusados por falta de `artifactregistry.repositories.downloadArtifacts` no `contabilizei-tools-production`. A receita para quando houver permissão está na IP-4637.
- O gcloud não troca um env que vem de secret (`DATABASE_URL` = `secret-alias-15`) por texto no mesmo comando. Para simular a queda, usar `--clear-cloudsql-instances`, que dá o mesmo `Can't reach database server` do incidente.
