---
name: 2026-12-07-queda-canais-admin-429
description: "Diagnóstico e recuperação da queda do atendimento-canais-admin em prd (429 'no available instance'): Cloud Run com instância única travada por uma importação por agente"
metadata:
  type: project
tags:
  - performance
titulo: "Queda do atendimento-canais-admin em prd (429) diagnosticada e recuperada em ~17 min"
data: 2026-12-07
periodo: 2026QD3
categorias: [incidente, qualidade]
impacto: alto
fontes: ["[[queda-429-instancia-unica-2026-12-07]]"]
---

# Queda do atendimento-canais-admin em prd (429) diagnosticada e recuperada

## Contexto

Em 07/12/2026, às 18:15 UTC, o front de canais (`atendimento-canais-admin`) parou de responder em prd: toda requisição voltava 429 ("rate exceeded").

## O que fiz

- Cruzei os logs de request do Cloud Run com as métricas de CPU e instâncias: o serviço roda com no máximo 1 instância, e um `POST /api/emissao/importacao-agente` (planilha do lote massivo) prendeu a CPU em 100% e o event loop do Node; o 429 era a fila do Cloud Run sem instância disponível, não rate limit.
- Descartei por teste local a hipótese de planilha com célula distante no `read-excel-file`.
- Sem permissão para atualizar o Cloud Run pela conta pessoal, recuperei o serviço re-executando o job `cloudrun-deploy-prd` do último pipeline verde, que criou uma revisão nova.
- Registrei o diagnóstico, a recuperação e as correções definitivas no vault.

## Resultado

Serviço de volta às 18:32 UTC (revisão `00206-mfv`), ~17 min fora. Ficaram mapeadas a causa (ponto único de falha com max 1 instância + trabalho pesado no event loop) e as correções (subir max instances, isolar a importação, timeout no modelo, log de início).

- Correção preventiva no mesmo dia: liveness probe no Cloud Run (mata a instância travada em ~30–50 s) e até 3 instâncias em prd ([pipeline!3793](https://gitlab.com/ctbz/devops/recursos/pipeline/-/merge_requests/3793)); healthz sem JWT e alertas novos de uptime e de 429 ([atendimento-canais-admin!259](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/259)). O backtest achou uma queda anterior (13/11/2026) que tinha passado sem alerta, porque a policy do projeto só contava 5xx.
- Em 08/12/2026 o healthz sem JWT foi revertido ([atendimento-canais-admin!261](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/261)): o Cloud Run de prd é alcançável pela internet, então a rota ficava aberta sem autenticação. As probes do Cloud Run aceitam o 302. O monitoramento saiu do Cloud Monitoring para o Uptime Kuma via Kong com key-auth, no padrão do experts-service ([[plano-uptime-kuma]]), e ficou documentada a exposição do `*.run.app`, que pula o IAP, para um card próprio.

## Evidências

- [[queda-429-instancia-unica-2026-12-07]]
- [[plano-uptime-kuma]]
- Job de recuperação: https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/jobs/18730219944
- Em 08/12/2026 o monitor do Uptime Kuma do canais-admin de prd foi criado (Thiago Geovane dos Santos, DevOps) e o PRD-181635 foi concluído. O plano trouxe o desenho para fechar o Cloud Run com o Kong como única entrada (artefato [[uptime-kuma-canais-admin]]).
