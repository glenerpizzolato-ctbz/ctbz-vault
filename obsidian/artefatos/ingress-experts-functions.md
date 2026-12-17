---
name: ingress-experts-functions
description: "Artefato Ingress das experts-functions (PRD-183049): explica visualmente que as functions do experts-functions estão com ingress all, que todo chamador real é interno (Pub/Sub, Eventarc, Scheduler, holerite → html-to-pdf) e a proposta de ingress internal com egress ALL_TRAFFIC só no email-holerites"
metadata:
  type: reference
tags:
  - artefatos
  - experts-functions
  - seguranca
  - cloud-run
link: https://claude.ai/artifact/Hr9gKLKrWs2psRyj5LWLAw
arquivo: arquivos/ingress-experts-functions.html
slug_artefato: 886f02de-dfb2-4057-9285-ce4a680443a4
criado_em: 2026-12-17
atualizado_em: 2026-12-17
retrato: "versão 1797524883-2d8c (exceção do html-to-pdf e validação em dev, MR !18) · Terraform do experts-functions na master d8d45e7 e catálogo infra/ do vault (2026-10-09)"
---

# Ingress das experts-functions

Link: https://claude.ai/artifact/Hr9gKLKrWs2psRyj5LWLAw. Cópia: [arquivos/ingress-experts-functions.html](arquivos/ingress-experts-functions.html).

## O que mostra

- Diagrama com alternância "Hoje (ingress all)" x "Proposta (internal)": internet chegando direto nas 6 functions x barrada com 404.
- Tabela function → onde roda → quem chama → ingress proposto → cuidado.
- O ponto de atenção do holerite chamando o html-to-pdf pela URL `run.app`, a mudança no módulo `terraform/modules/cloud_run` e o rollout dev → prd com rollback.

## Conclusão principal

Atualização (2026-12-17, versão 2): o `experts-nfs` também chama o html-to-pdf pela internet, então ele fica `all` por enquanto (commit 3bbca74); as outras 3 ficaram `internal` e foram validadas em dev (evidências na PRD-183212).

Nenhum chamador é externo, então todas ficam `internal`, sem LB/Cloud Armor/Kong. O `email-holerites` tem `egress = PRIVATE_RANGES_ONLY`, então a chamada ao html-to-pdf (IP público do `run.app`) sai pela internet e seria barrada; ele precisa de `egress = ALL_TRAFFIC` (com Private Google Access na `o11y-cloudrun-subnet`). `pendencias-oportunidades` e `zendesk-organizations-update` estão fora do Terraform (gcloud).

## Outros repositórios (conferido em 2026-12-17)

- `pipeline` (`custom/ctbz/experts/backend/experts-functions*.yml`): só roda `terraform plan/apply` do repo, sem `--ingress`/`--vpc-egress`; nada a mudar. A troca de ingress/egress é update in-place, então não bate na trava de destroy/replace do plan.
- `experts-dominios-functions`: repo legado (Bitbucket, último commit jan/2025) que tinha o Terraform da `pendencias-oportunidades`; não muda, o ingress dela vai por gcloud.
- `function-zendesk-organizations-update`: nenhum repo local tem o código; dono a descobrir.
- Subnet `o11y-cloudrun-subnet` (projeto `contabilizei-shared-vpc`): nossa conta não tem `compute.subnetworks.get`; Private Google Access precisa ser confirmado com DevOps.
- Nenhuma das 6 functions tem `allUsers` como invoker (só `experts-api-gateway` e `experts-zendesk` têm, fora do escopo).

## Quando atualizar

Ao implementar o PRD-183049 (se a proposta mudar) ou ao surgir um chamador novo de alguma function.

## Relacionadas

- [[_experts-functions-indice|experts-functions]] · [[dependencias-experts-functions]]
