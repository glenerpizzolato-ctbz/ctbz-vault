---
name: terraform-prd-invalid-jwt-signature
description: terraform-resources-prd (e jobs que usam a chave do Vault) falhando no terraform init com invalid_grant "Invalid JWT Signature" - chave recém-criada que ainda não propagou; retry depois de ~1 min resolve
metadata:
  type: reference
tags: [ci, terraform, vault, gcp]
---

# `terraform-resources-prd` com `Invalid JWT Signature`

**Sintoma:** o job falha no `terraform init`, antes de qualquer plano:

```
Error: Failed to get existing workspaces: querying Cloud Storage failed: Get "https://storage.googleapis.com/storage/v1/b/ctbz-terraform-state/o?...": oauth2: cannot fetch token: 400 Bad Request
Response: {"error":"invalid_grant","error_description":"Invalid JWT Signature."}
```

**Causa:** o próprio job pega uma chave nova da SA do Vault (`vaultpipeline-kuber-<n>@<projeto>.iam.gserviceaccount.com`, passos "Adquirindo key" e "Validando chave gerada") e usa a chave ~4 s depois. Às vezes o GCP ainda não propagou a chave nova, e o token é recusado. Não é erro de código nem de permissão: com a mesma SA e o mesmo tempo, o job passa em outros dias. O aviso `Cloud Resource Manager API has not been used in project ...` que aparece antes é ruído e não tem relação com a falha.

**Visto em 2026-12-21:** falhou no `microsservico-agrupamento-guias` (duas tentativas seguidas, às 16:55 e 16:56 UTC), no `bots-api` (o retry 2 min depois passou) e no `zendesk-agents` (o retry 3 min depois passou). Ou seja, era uma janela de propagação lenta no GCP, afetando vários repositórios.

**O que fazer:** esperar ~1–2 min e dar retry no job. Retries seguidos, com segundos de intervalo, tendem a falhar de novo, porque cada um gera uma chave nova. O `helm-deploy-gke-prd` depende dele e fica `skipped` até o terraform passar.

Caso parecido, mas com outra causa: a chave do `service-account-prd` revogada por demora em rodar o job seguinte, em [[build-e-imagem]] (experts-functions). No atendimento-zendesk, ver [[deploy-dev-e-prd]].
