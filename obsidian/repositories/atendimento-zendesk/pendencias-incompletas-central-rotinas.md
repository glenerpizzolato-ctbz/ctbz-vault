---
name: pendencias-incompletas-central-rotinas
description: "Por que a rota de pendências (hub-eficiencia) volta completo=false e o app Dados do Cliente mostra 'Algumas pendências podem não aparecer': timeout de 2,5 s e 500 da Central de Rotinas, quase sempre em dev, raro em prd"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - zendeskapp-dados-basicos-cliente
  - pendencias
repositorio: atendimento-zendesk
---

# Pendências incompletas: Central de Rotinas em dev x prd

Investigado em 09/12/2026 (PRD-180705/PRD-180706), sobre o `master` do atendimento-zendesk.

## De onde vem a mensagem

O app `zendeskapp-dados-basicos-cliente` mostra "Algumas pendências podem não aparecer: uma das fontes não respondeu." quando `GET /zendeskapps/hub-eficiencia/tickets/{id}/pendencias` volta `completo: false`. No back (`src/domain/zendeskapps/hub-eficiencia/cliente/pendencias/montagem.ts`), `completo = painel OK && motor OK`. O campo `fontes` da resposta diz qual falhou (`PAINEL_ASSESSOR` ou `MOTOR_PENDENCIAS`).

- **Painel do Assessor** (`fonte-painel.ts`): consulta `cliente_resumo` + `sync_control` no banco painel-assessor. Só falha se a consulta der erro ou não houver linha de carga. Em dev (`service=dev_crm_painel_assessor`, proxy `sql_crm_dev`) a carga estava em dia (177 mil linhas, carga em 09/12 20h02).
- **Motor / Central de Rotinas** (`fonte-motor.ts`): `GET {central-rotinas}/auth/todas-pendencias-e-rotinas/{cnpj}` com **timeout de 2,5 s** (`TIMEOUT_MOTOR_PENDENCIAS_MS`, meta de p95 de 3 s), sem nova tentativa. Timeout, 5xx, 500 (CNPJ sem empresa) ou corpo sem `pendencias` viram ERRO.

## Números (logs do App Engine `plataforma-central-rotinas`, 09/12/2026)

| Ambiente | Projeto | Amostra | 500 | p50 | p95 | p99 | > 2,5 s |
|---|---|---|---|---|---|---|---|
| dev | `contabilizeiapp-dev-03` | 159 chamadas em 24 h | 42 (26%) | 2,81 s | 37 s | 55 s | 41% |
| prd | `contabilizeiapp` | 3.000 chamadas em ~27 min | 0 | 0,93 s | 1,62 s | 3,41 s | ~2% |

Em dev ~2 de cada 3 consultas saem incompletas: a instância esfria (pouco tráfego, picos de 10 a 55 s) e muito CNPJ de teste não existe na plataforma de dev (500 em ~0,1 s). Em prd a mensagem também aparece, mas na cauda (~2% das consultas, mais a latência de rede do GKE até o App Engine).

Consulta usada: `gcloud logging read 'resource.type="gae_app" AND resource.labels.module_id="plataforma-central-rotinas" AND protoPayload.resource:"todas-pendencias-e-rotinas"' --project <projeto> --format='value(protoPayload.status,protoPayload.latency)'`.

No atendimento-zendesk, a falha loga `[hub-eficiencia] Central de Rotinas falhou nas pendências: <name> (<code>)` (ECONNABORTED = timeout) e a telemetria `pendencias_consultadas` traz `fontes` por consulta.
