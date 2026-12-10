---
name: fluxo-microsservico-agrupamento-guias
description: "Artefato Fluxo do agrupamento de guias: fluxo completo do microsservico-agrupamento-guias - quem pede o agrupamento no dia 15 (3 lotes do faturamento-worker), seleção de guias e parcelas, efetivação e PDF, alterações depois do agrupamento, status (com números de prod), diagnóstico de aumento de imposto, crons e roteamento da notificação, callbacks, retry, infra, rotas e armadilhas"
metadata:
  type: reference
tags:
  - artefatos
  - microsservico-agrupamento-guias
  - agrupamento-guias
  - notificacao
link: https://claude.ai/artifact/6TkJ23hHb6AfkvDTbyPPHL
arquivo: arquivos/fluxo-microsservico-agrupamento-guias.html
slug_artefato: 2c39b63a-cb24-4265-a9aa-33712d8aa27b
criado_em: 2026-12-10
atualizado_em: 2026-12-10
retrato: "microsservico-agrupamento-guias master 7e5f0089 (10/12/2026) · plataforma-faturamento-worker master no GitLab (ctbz/fiscal-impostos/geral) · plataforma-app-config prod/cron.yaml · Cloud Scheduler atendimento-canais-prd em 10/12/2026 · contagens de prod da competência 202610"
---

# Fluxo do agrupamento de guias

Link: https://claude.ai/artifact/6TkJ23hHb6AfkvDTbyPPHL (artefato próprio, privado até ser compartilhado). Cópia do HTML: [arquivos/fluxo-microsservico-agrupamento-guias.html](arquivos/fluxo-microsservico-agrupamento-guias.html).

Substitui, como visão geral, o `docs/architecture.drawio` do repositório, que está desatualizado em partes (crons do `impostos-scheduler`, Mandrill/Twilio, rotas antigas).

## O que mostra

- Diagrama de fluxo em 4 colunas (origem → tópicos → microsserviço → saída) com reprocessamento e callbacks.
- Calendário das crons por hora nos dias 15 a 19 (agrupamento, reprocessamento, e-mail e WhatsApp por público, diagnóstico BP pausado).
- Quem pede o agrupamento (3 crons do App Engine → lotes do faturamento-worker → `agrupar-guias-empresa`) e o que o serviço faz com o pedido.
- Regras de seleção de guias e parcelas, leitura dos status dos documentos, efetivação e geração do PDF (senha, bucket, caminho).
- Tabela do que cada evento de guia/parcela faz com o grupo depois do agrupamento.
- Status do grupo com a contagem de 202610, diagnóstico de aumento de imposto, notificação (busca, roteamento, templates), callbacks com a contagem de 202610, retry/idempotência, infra, rotas e armadilhas.

## Conclusão principal

O agrupamento é pedido uma vez por mês (dia 15, 00:00) e só para Experts (Simples e LP) e BP no Lucro Presumido: a rota do BP Simples existe no faturamento-worker, mas nenhum cron a chama. Depois disso, os eventos de guia e parcela decidem o destino do grupo: só `SUCESSO_AGRUPAMENTO` é notificado, os erros de operação (`ERRO_NOVA_GUIA`, `ERRO_GUIA_ALTERADA*`…) são finais e `AGRUPAMENTO_SEM_GUIA` não volta sozinho. Em 202610, 72% dos 31.493 grupos chegaram a sucesso; o e-mail teve 99,9% de SUCESSO e o WhatsApp 83%.

## Quando atualizar

- Mudança de cron (App Engine ou Cloud Scheduler), de público/plano/regime, de regra de elegibilidade de guia ou parcela, de status, de template ou de tópico.
- Quando a notificação migrar de vez para o [[_agrupamento-guias-service-indice|agrupamento-guias-service]].
- Os números de prod são um retrato de 202610; atualizar se for usar a página para falar de outra competência.

Relacionadas: [[_microsservico-agrupamento-guias-indice|microsservico-agrupamento-guias]], [[notificacao-agrupamento-experts-bp-lp]], [[notifications-regression-tests]], [[envio-empresas-agrupamento-guias]], [[telefone-do-grupo-guia]].
