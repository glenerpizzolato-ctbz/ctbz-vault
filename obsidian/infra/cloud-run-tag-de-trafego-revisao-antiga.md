---
name: cloud-run-tag-de-trafego-revisao-antiga
description: "Tag de tráfego do Cloud Run (ex: homolog) mantém uma revisão antiga acessível numa URL própria (<tag>---<serviço>), mesmo com 0% de tráfego, contornando correções e configurações novas"
metadata:
  type: reference
tags:
  - infra
  - cloud-run
  - seguranca
---

# Cloud Run: tag de tráfego deixa revisão antiga no ar

Uma tag de tráfego (`gcloud run services update-traffic --set-tags homolog=<revisão>` ou `--tag` no deploy) mantém a revisão marcada acessível em `https://<tag>---<serviço>-<hash>.a.run.app`, mesmo com 0% do tráfego principal. A revisão roda com a config **dela** (env, imagem, gen), não com a do serviço.

- **Risco**: uma correção de segurança deployada na revisão nova não vale para a URL da tag. Variáveis em texto puro da época (ex: tokens via `--set-env-vars`) continuam na revisão. O IAM é do serviço (tirar `allUsers` vale para a tag também), mas até lá a URL antiga segue pública.
- **Como achar**: `gcloud run services describe <svc> --project <p> --region us-central1 --format=json | jq '.status.traffic'` (entradas com `tag` e `url`). Revisões com segredo em texto puro: `gcloud run revisions list --service <svc> ... --format=json | jq '[.[] | select([.spec.containers[0].env[]? | has("value")] | any)] | length'` (filtrar pelos nomes dos segredos).
- **Remover**: `gcloud run services update-traffic <svc> --project <p> --region us-central1 --remove-tags <tag>`. Depois, apagar as revisões antigas com segredo (`gcloud run revisions delete`), que ficam guardadas mesmo sem tráfego.
- **Ao validar um primeiro deploy por pipeline nova** (ex: migração Bitbucket → GitLab), conferir tags de tráfego e revisões antigas junto com o serviço.

Caso: [[seguranca-rotas-anonimas-prd-181363|experts-alertas]] (prd, tag `homolog` → revisão de 2024, 2026-12-08).
