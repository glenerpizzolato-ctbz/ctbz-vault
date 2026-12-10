---
name: gatilho-agrupamento-e-sem-guia
description: "Quem dispara o agrupamento de guias (3 crons do App Engine no dia 15 00:00, sem BP Simples) e por que um grupo em AGRUPAMENTO_SEM_GUIA, GUIAS_AGUARDANDO_GERACAO ou erro de operação não volta sozinho"
metadata:
  type: reference
tags:
  - microsservico-agrupamento-guias
  - plataforma-faturamento-worker
  - agrupamento-guias
atualizado_em: 2026-12-10
---

# Gatilho do agrupamento e grupos que não voltam sozinhos

Conferido em 2026-12-10 no código da master (`7e5f0089`) e no `plataforma-app-config`.

## Gatilho

- O agrupamento é pedido **uma vez por mês**: o cron do App Engine (`ctbz/devops/recursos/plataforma-app-config`, `prod/cron.yaml`) chama no dia 15 às 00:00 os lotes Experts Simples, Experts LP e BP LP do `plataforma-faturamento-worker`, que publicam um pedido por empresa em `agrupar-guias-empresa` (detalhes em [[envio-empresas-agrupamento-guias]]). **BP Simples não tem cron**, então não ganha grupo.
- O serviço só aceita a competência atual (mês anterior ao corrente); se o grupo já existir fora de `ERRO_SISTEMA`/`ERRO_GERACAO_PDF_AGRUPAMENTO`/`AGRUPAMENTO_SEM_GUIA`, o pedido cai em `AgrupamentoJaExisteException` e é ignorado.
- O `docs/architecture.drawio` do repo ainda mostra as crons do `impostos-scheduler` e o envio por Mandrill/Twilio: está desatualizado nesse ponto.

## Quem volta e quem não volta

| Status | Como sai |
| --- | --- |
| `ERRO_SISTEMA`, `ERRO_GERACAO_PDF_AGRUPAMENTO` | cron `ms-agrupamento-guias-cron-reprocess-group` (16 a 19, 02:30) e qualquer evento de guia/parcela do grupo |
| `GUIAS_COM_ERRO`, `GUIAS_AGUARDANDO_GERACAO` | só com um evento de guia/parcela do grupo (`AnalisaAlteracaoGuiaServiceImpl` → `reprocessar`); a cron não pega |
| `AGRUPAMENTO_SEM_GUIA` | **nenhum evento o reprocessa** (`isAgrupamentoSemGuia` retorna sem fazer nada); só um novo pedido de agrupamento (rota do faturamento-worker com `periodoApuracao`, ou `POST /agrupamento-guias`) |
| Erros de operação (`ERRO_NOVA_GUIA`, `ERRO_GUIA_ALTERADA`, `*_ARQUIVO_ALTERADO`, `*_RECORRENTE`, equivalentes de parcela) | finais: um novo evento só troca para `*_RECORRENTE` |

Na competência 202610 de prd: 22.591 `SUCESSO_AGRUPAMENTO`, 5.559 `AGRUPAMENTO_SEM_GUIA`, 2.090 `ERRO_GUIA_ALTERADA_RECORRENTE`, 419 `ERRO_NOVA_GUIA`, 268 `GUIAS_COM_ERRO`, 165 `ERRO_GERACAO_PDF_AGRUPAMENTO`, 78 `GUIAS_AGUARDANDO_GERACAO` (de 31.493).

## Armadilha: falha de consumer não é reentregue

O `AbstractConsomer` dá `ack` no `finally` mesmo quando o processamento falha: o Pub/Sub nunca reentrega. Só o agrupamento tem retry próprio (tópico `ms-agrupamento-guias.p2p.agrupar-guias-retry`, 3 tentativas); um evento de guia que falhar fica perdido até o próximo evento daquela guia.

Visão geral: artefato [[fluxo-microsservico-agrupamento-guias]].

## Testar o agrupamento em dev (desde o !109 não há rota REST)

O `POST /agrupamento-guias` foi removido no !109 (PRD-182055). Para disparar um agrupamento em dev, publicar o `AgrupamentoGuiasDTO` no tópico do produtor: `gcloud pubsub topics publish agrupar-guias-empresa --project contabilizei-impostos-teste --message '{"idEmpresa":99000000000990,"cnpj":"99000000000990","ano":2026,"mes":11,"responsavel":"...","email":"...","telefone":"...","regimeTributario":"LUCRO_PRESUMIDO","planoPagamentoEmpresa":"BASICO"}'`. A subscription `ms-agrupamento-guias.sub.agrupar-guias` (atendimento-canais-dev) puxa a mensagem, e o `grupo_guia` aparece em segundos (empresa sem guias fica `AGRUPAMENTO_SEM_GUIA`). Testado em 2026-12-10.
