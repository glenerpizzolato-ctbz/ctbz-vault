---
name: envio-empresas-agrupamento-guias
description: "Quais empresas o plataforma-faturamento-worker envia ao microsservico-agrupamento-guias (tópico agrupar-guias-empresa) por plano e regime, e a mudança de 2026-10-22 que tirou a restrição a EXPERT_ESSENCIAL"
metadata:
  type: reference
tags:
  - plataforma-faturamento-worker
  - microsservico-agrupamento-guias
atualizado_em: 2026-12-10
---

# Envio das empresas ao agrupamento de guias

- **Repositório vigente**: GitLab `ctbz/fiscal-impostos/geral/plataforma-faturamento-worker` (id 81728993). O clone em `~/repositories/plataforma-faturamento-worker` aponta para o Bitbucket antigo (parado em 2026-04-14): ler o código pelo `glab api` ou reclonar.
- `AgrupamentoGuiasFacade.enviaMsAgrupamentoGuia(idEmpresa, periodo)` publica o `EmpacotamentoGuiasDTO` no tópico `agrupar-guias-empresa` (projeto `contabilizei-impostos`); o microsservico monta o `grupo_guia` na madrugada do dia 15.
- **Até 2026-10-22**: só ia empresa com plano `EXPERT_ESSENCIAL` (`isClienteExpert`). Empresa que estava em plano BP (ex: AVANCADO) no dia 15 não ganhava `grupo_guia` nem `historico_processamento_grupo_guia` naquela competência, e portanto nenhuma notificação (caso do PRC-153307, 202603–202605).
- **Desde 2026-10-22** (commit `2d62f7b2`, "segrega agendamento de agrupamento de guias por regime e plano"): quatro lotes, `buscaEmpresasExpertAgrupamentoEmLote` (Experts Simples), `buscaEmpresasExpertLPAgrupamentoEmLote`, `buscaEmpresasLucroPresumidoBPAgrupamentoEmLote` e `buscaEmpresasSimplesBPAgrupamentoEmLote`; `isClienteExpert` passou a aceitar `EXPERT_PRO`. Cada lote é uma tarefa paginada sobre as empresas `ATIVO` do regime (`EmpresasAtivasESimplesQuery` / `EmpresasAtivasELucroPresumidoQuery`, 20 por página), e o processor (`AbstractAgrupamentoGuiaProcessor.deveEnfileirar`) enfileira na fila `FATURAMENTO` um `POST /rest/worker/agrupamento-guia/envia-empresa-ms-agrupamento-guia/{idEmpresa}` por empresa: Experts SN = Simples + Experts, Experts LP = LP + Experts, BP LP = LP + não Experts, BP Simples = Simples + não Experts. O DTO ganhou `regimeTributario` e `planoPagamentoEmpresa`.
- **Gatilho (conferido em 2026-12-10)**: o cron do App Engine do monolito, em `ctbz/devops/recursos/plataforma-app-config` (`prod/cron.yaml`), chama três servlets do worker no **dia 15 às 00:00** (America/Sao_Paulo): `/fiscal/cron/experts/empacotamento-guia` (→ lote Experts Simples), `/fiscal/cron/experts-lp/empacotamento-guia` e `/fiscal/cron/lucro-presumido-bp/empacotamento-guia` (mapeados no `web.xml` para `EmpacotamentoGuia`, `EmpacotamentoGuiaExpertLP` e `EmpacotamentoGuiaLucroPresumidoBP`). **Não existe cron para o lote BP Simples** (`busca-empresas-simples-agrupamento-guia-lote` só roda chamado à mão), e prd confirma: a competência 202610 não tem nenhum `grupo_guia` BP + `SIMPLES` (23.239 Experts Simples, 4.189 Experts LP, 4.065 BP LP). Para reenviar uma empresa: `POST /rest/worker/agrupamento-guia/envia-empresa-ms-agrupamento-guia/{idEmpresa}/periodoApuracao/{AAAAMM}`.
- Diagnóstico por CNPJ: skill `analyze-company-tax-notifications` (causa `FORA_DO_AGRUPAMENTO_PLANO` / `SEM_GATILHO`).

Fluxo completo do lado do microsserviço: artefato [[fluxo-microsservico-agrupamento-guias]].

Relacionado: [[PRD-174011 - Cliente não recebe notificação do agrupamento de guias]], [[notificacao-agrupamento-experts-bp-lp]].
