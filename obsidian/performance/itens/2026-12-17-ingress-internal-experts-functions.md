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
- 2026-12-18: implementei a ação "falhar rápido sem banco" do IP-4633 (branch `feat/IP-4632`, commit `90bf4fe7`): o `DatabaseModule` passou a tentar o `$connect()` 5 vezes com backoff (1s a 8s) e, sem banco, derruba o boot, então o Cloud Run não troca o tráfego para uma revisão quebrada, que foi o agravante do incidente.
- **Plano de ação, item 6 (2026-12-18)**: auditoria da emissão massiva no atendimento-canais-admin, que não gravava nada e não deixou descobrir quem tentou criar o lote no incidente. São 6 escritas auditadas (lote, emissão, exclusão com o retrato anterior, aviso no WhatsApp e importação da planilha), com `ok`/`bloqueado`/`erro`. A planilha não é guardada (LGPD): ficam o SHA-256 e os números da leitura. Corrente de MRs atendimento-canais-admin !293, !294 e !295, com 100% de cobertura no que é novo. Nota: [[auditoria]].
- 2026-12-18: validei a ação em dev e localmente (5 de 5 cenários, inclusive o banco fora do ar e o banco voltando no meio das tentativas) e documentei na sub-task de teste [IP-4637](https://contabilizeicontabilidade.atlassian.net/browse/IP-4637).
- 2026-12-18: deploy em prd (revisão `experts-nfs-00235-lnq`) monitorado por ~13 min: boot conectou na 1ª tentativa, 0 de 5xx em ~40 mil requisições e nenhum erro de banco (registrado na IP-4637).

## Desdobramento 18/12/2026: alerta de 5xx do experts-nfs com abertura de IP

- Revisei os alertas do incidente IP-4632: nenhum disparou para os 5xx. O SLO do experts-nfs tinha alerta de burn rate impossível de atingir (burn rate > 10 sobre meta de 90%), e a regra `HTTP Error % • CANAIS` (> 10% por 5 min) ficou só em `Pending`, além de mandar para um contact point que não abre IP.
- Com backtest de 30 dias (zero falso positivo), criei no Grafana a regra `experts-nfs - Taxa de 5xx > 2% em 5 min (mín. 30 5xx) • IP` no contact point que abre IP pelo JSM Ops. Ela teria detectado o incidente ~6 min antes da detecção manual. Começou em P3 (validação). Detalhes: [[experts-nfs-sem-banco-egress-2026-12-17]].
