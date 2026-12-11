---
name: terraform-na-pipeline
description: O atendimento-zendesk não usa Terraform (tópicos criados à mão); se um dia usar, como rodar na pipeline do componente ci-cd (jobs terraform-resources-*), o que precisa ser habilitado no repo do DevOps e a armadilha do GCLOUD_PROJECT_TERRAFORM apontar para atendimento-canais
metadata:
  type: reference
tags: [atendimento-zendesk, terraform, ci, pubsub]
---

# Terraform na pipeline do atendimento-zendesk

- **Até o PRD-182441 o repo nunca teve Terraform** (nenhum `.tf` no master nem no histórico). Os tópicos e subs do app no `contabilizei-crm(-dev)` foram criados à mão, por `gcloud pubsub ... create` ou pelo console (audit log: ex. `whatsapp-ativo-status.hubspot-sub` e a DLQ por gcloud em 2026-09-16, `meta-webhooks-templates.dlq` em 2026-11-12, `enviar-arquivo-ticket` pelo console em 2026-09-03). Para ver quem criou: `gcloud logging read 'protoPayload.methodName="google.pubsub.v1.Publisher.CreateTopic"' --project contabilizei-crm-dev --freshness=400d`.
- No PRD-182441 chegamos a pôr `terraform/{dev,prd}` no !318 (estrutura do survey-service), mas **decidimos (2026-12-11) seguir criando à mão**, como o resto do repo; o Terraform saiu do MR. Os comandos `gcloud` do tópico/sub/DLQ ficaram na sub-task PRD-182446.
- Os jobs `terraform-resources-dev/prd` (template `templates/terraform-resources/template.yml` do `ctbz/devops/recursos/pipeline/ci-cd`) só existem com `TERRAFORM_RESOURCES_ENABLED: true`, `TERRAFORM_RESOURCES_IMAGE: $GCLOUD_CONTAINER` e `TERRAFORM_RESOURCES_BEFORE_SCRIPT: $PREPARE_SA_SCRIPT` no arquivo do projeto no repo do DevOps (`custom/ctbz/atendimento/geral/atendimento-zendesk.yml`; ver o `survey-service.yml` como exemplo). São manuais e só no master/tag.
- **Armadilha**: a variável `GCLOUD_PROJECT_TERRAFORM` do atendimento-zendesk é `atendimento-canais-dev`/`atendimento-canais-prd`, mas os tópicos do app ficam no `contabilizei-crm(-dev)` (o `PubSubName.getTopicName` usa o `gcp.projectId` da config). O Terraform declara `project = "contabilizei-crm(-dev)"` explicitamente; a SA que roda o job precisa de permissão de Pub/Sub nesse projeto (o roleset `pipeline-cloudrun` do `contabilizei-crm(-dev)` não tem `pubsub.*`). Confirmar com o DevOps antes do primeiro apply.
- Os workers usam `createSubscriptions: false`: a sub precisa existir antes do deploy do worker.
