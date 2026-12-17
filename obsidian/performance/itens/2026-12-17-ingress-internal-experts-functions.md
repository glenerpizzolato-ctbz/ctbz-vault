---
name: 2026-12-17-ingress-internal-experts-functions
description: "experts-functions: functions do Cloud Run saem do ingress all para internal (Segurança P1), com mapa de chamadores, achado do experts-nfs e validação em dev"
metadata:
  type: project
tags:
  - performance
titulo: "experts-functions: ingress das functions restrito a tráfego interno (Segurança P1)"
data: 2026-12-17
periodo: 2026QD3
categorias:
  - seguranca
impacto: medio
fontes:
  - "[[PRD-183049]]"
  - "[[ingress-experts-functions]]"
  - "[[testar-functions-dev]]"
---

## Contexto

PRD-183049 (Segurança P1): as functions do `experts-functions` estavam com ingress `all` em dev e prd (o Terraform não declarava, valia o padrão), ou seja, as URLs `run.app` respondiam para a internet inteira.

## O que fiz

- Mapeei os chamadores de cada function (Pub/Sub push, Eventarc, Cloud Scheduler, holerite → html-to-pdf, outros repositórios) e mostrei num artefato visual que nenhum precisava de borda (LB/Cloud Armor/Kong).
- Achei a armadilha do holerite: ele chama o html-to-pdf pela URL `run.app` com egress `PRIVATE_RANGES_ONLY`, ou seja, pela internet; o ingress interno quebraria o PDF. Solução: egress `ALL_TRAFFIC` só no holerite.
- Módulo `cloud_run` com `ingress` interno por padrão e `vpc_egress` configurável (MR experts-functions!18). O html-to-pdf ficou `all` por causa do experts-nfs, que também o chama pela internet; follow-up na PRD-183364.
- Subi a branch em dev e validei pelos gatilhos reais: e2e do holerite 23/23, email-sender pelo Eventarc, clientes-emails pelo Scheduler e 404 de fora nas 3 functions internas. Evidências na PRD-183212.

## Resultado

- 3 de 4 functions de dev deixaram de ser alcançáveis pela internet (404), sem regressão nos fluxos de holerite, e-mail e relatório.
- Prd e as duas functions fora do Terraform ficam para depois do merge.

## Evidências

- [MR experts-functions!18](https://gitlab.com/ctbz/experts/backend/experts-functions/-/merge_requests/18) · [PRD-183212](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183212) (comentário de validação) · [PRD-183364](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183364)
- [[ingress-experts-functions]] (artefato hoje x proposta)

## Incidente no experts-nfs (2026-12-17)

- O deploy do egress `ALL_TRAFFIC` no experts-nfs (!355) derrubou o acesso ao banco em prd por ~17 min (2.589 respostas 500). Detectei na validação pós-deploy (~11 min depois), mapeei o impacto por rota, conduzi o rollback dos dois MRs e achei a causa (falha de conexão no boot + `prisma = null` sem retry no `DatabaseModule`), inclusive por que dev não mostrou o problema. Registro em PRD-183364.
- Registrei o incidente formal [IP-4632](https://contabilizeicontabilidade.atlassian.net/browse/IP-4632) (3 - Médio, MTTR 00h22, MTTD 00h11), com linha do tempo, impacto, 5 porquês e lições, e o resolvi no mesmo dia. Também abri à mão o plano de ação [IP-4633](https://contabilizeicontabilidade.atlassian.net/browse/IP-4633) com 6 ações: DLQ, alerta de 5xx com IP automático, fail fast sem banco, causa com SecOps, pendências e auditoria do lote massivo.
