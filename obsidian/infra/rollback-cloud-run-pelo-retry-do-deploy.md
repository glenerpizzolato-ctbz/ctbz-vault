---
name: rollback-cloud-run-pelo-retry-do-deploy
description: "Rollback de Cloud Run em prd sem job novo nem permissão extra: retry do service-account-prd e do deploy-prd da última pipeline boa (experts-nfs e experts-functions); riscos do Terraform antigo e limites"
metadata:
  type: reference
tags:
  - infra
  - deploy
  - rollback
  - cloud-run
criado_em: 2026-12-23
---

# Rollback de Cloud Run pelo retry do deploy anterior

O time não consegue usar o `gcloud run services update-traffic` (falta `artifactregistry.repositories.downloadArtifacts` em `contabilizei-tools-production`), mas **não precisa reverter o código para voltar o serviço**: basta repetir o deploy da última pipeline boa. Vale para os repositórios que fazem deploy com Terraform pelo `deploy-prd`, como o experts-nfs e o experts-functions.

Usado no [[experts-nfs-sem-banco-egress-2026-12-17|IP-4632]] (2026-12-17):

| Serviço | Pipeline repetida | `deploy-prd` criado (UTC) | Revisão boa no ar (UTC) |
| --- | --- | --- | --- |
| experts-nfs | 3213044668 | 17:54:57 (o `service-account-prd` foi às 17:54:24) | 17:56:27 |
| experts-functions (html-to-pdf) | 3214120024 | 18:00:31 | 18:01:38 |

## Passo a passo

1. **Achar o último deploy bom** (o primeiro da lista é o que está em prd):

    ```bash
    glab api "projects/ctbz%2Fexperts%2Fbackend%2Fexperts-nfs/deployments?environment=prd&status=success&order_by=id&sort=desc&per_page=5" \
      | jq -r '.[] | [.created_at, .sha[0:8], .deployable.pipeline.web_url] | @tsv'
    ```

2. **Ver o que sai de prd**: `git log --oneline <sha bom>..<sha em prd>` e `git diff <sha bom> <sha em prd> -- terraform/`. Se um recurso foi criado nesse intervalo (tópico, assinatura, fila), o Terraform antigo o apaga: nesse caso, não usar este caminho sem avaliar.
3. Na pipeline boa, dar retry no **`service-account-prd`** e esperar ficar verde. A credencial dele vence em 1h.
4. Na mesma pipeline, dar retry no **`deploy-prd`**.
5. **Validar**: a revisão nova com 100% do tráfego (`gcloud run services describe <serviço> --project contabilizei-experts-prd --region us-central1 --format='yaml(status.traffic)'`) e os 5xx zerados ([[deploy-saude-pos-deploy]]).
6. **Reverter o código na `master`** em seguida. Sem isso, o próximo deploy traz o problema de volta.

É deploy em produção: um agente mostra a pipeline escolhida e o que sai de prd, e espera o ok antes do retry.

## O que volta e o que não volta

- **Volta**: a imagem e o `terraform/` do commit antigo (egress, ingress, env, memória).
- **Não volta**: migrations, dados gravados e as variáveis de CI do repo `pipeline`, que valem com o valor de hoje.

## Limites

- **30 dias**: o `deploy-prd` usa o artefato do `build-push-container`, que vence nesse prazo. Depois disso, revert e deploy novo.
- **Trava do experts-functions**: o `deploy-prd` falha se o plan apagar ou recriar recurso ([[experts-functions-deploy-prd-trava-destroy]]). O do experts-nfs não tem essa trava e aplica direto.
- **"You are not authorized to run this manual job"**: conferir em Settings → CI/CD → General pipelines se o retry de deploy antigo está permitido. Em 2026-12-23 estava, nos dois repositórios.
- **Não é instantâneo**: cria uma revisão nova, com ~1 a 2 min até o tráfego mudar.

## Histórico

- O template de Cloud Run da pipeline central teve um job `cloudrun-rollback-prd` (só `APP_TYPE: cloudrun`), removido pelo DevOps em 2026-09-17 (commit `b848f8a7c`) por HTTP 429 na API do GitLab.
- O aida-back adotou este mesmo caminho no ADR-015 (`.context/workflows/rollback-prd.md`), como padrão indicado pelo DevOps. Lá o deploy não é Terraform, então só a imagem volta.
- Um job próprio de rollback por tráfego foi avaliado em 2026-12-23 ([pipeline!4064](https://gitlab.com/ctbz/devops/recursos/pipeline/-/merge_requests/4064), fechado): ganharia no máximo ~1 a 2 min (estimativa) e seria mais código para manter.
