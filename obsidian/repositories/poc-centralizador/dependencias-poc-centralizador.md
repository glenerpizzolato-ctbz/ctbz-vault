---
name: dependencias-poc-centralizador
description: "Dependências do poc-centralizador: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - poc-centralizador
repositorio: poc-centralizador
---

# Dependências do poc-centralizador

O que o `poc-centralizador` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

## Consome

### Repositórios internos

_Nada confirmado ainda._

### Libs internas

_Nada confirmado ainda._

### Infra GCP

_Nada confirmado ainda._

### Bancos e dados

_Nada confirmado ainda._

### Terceiros

- Grafana (`grafana.ctbz.com.br`): publica dashboards (`POST /api/dashboards/db`) e regras (`POST /api/ruler/grafana/api/v1/rules/<folder>`) — contrato em `docs/devops-pipeline-setup.md`

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

_Nada confirmado ainda._

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-12-23 sobre `master` @ `f50310f9` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

_Nenhum._

### Repositórios que citam este

_O nome `poc-centralizador` é comum demais para busca por token; procurar pelo host, rota ou tópico._

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

_Nenhum recurso do catálogo citado._

### Bancos e dados

- Tabelas/datasets do BigQuery citados: `contabilizei-data.cloudsql_contabilizei_fechamento_movimentacao_trusted.movimentacao_banco`, `contabilizei-data.cloudsql_contabilizei_fechamento_movimentacao_trusted.movimentacao_conta_bancaria`, `contabilizei-data.cloudsql_contabilizei_fechamento_movimentacao_trusted.movimentacao_extrato`, `contabilizei-data.cloudsql_contabilizei_fechamento_movimentacao_trusted.movimentacao_lancamento_usuario`, `contabilizei-dataflow.contabilizeiapp_raw_streaming.historicoimportacaonfse`, `contabilizei-dataflow.contabilizeiapp_raw_streaming.loghistoricoimportacaonfse`, `contabilizei-dataflow.dw_cloudsql_fiscal.contrato_aluguel`, `contabilizei-dataflow.dw_cloudsql_fiscal.mensalidade`, `contabilizei-dataflow.dw_contabilizei_contabil_jobs.correcao_lancamento_usuario_pendente`, `contabilizei-dataflow.dw_contabilizei_fechamento.consentimento`, `contabilizei-dataflow.dw_contabilizei_fechamento.exercicio_contabil`, `contabilizei-dataflow.dw_contabilizei_fechamento.lancamento`, `contabilizei-dataflow.dw_contabilizei_fechamento.memoria_calculo_reinf`, `contabilizei-dataflow.dw_contabilizei_fechamento.movimentacao`, `contabilizei-dataflow.dw_contabilizei_fechamento.socio` …

### Terceiros

- APIs públicas (CNPJ/CEP): `viacep.com.br` em `services/microservico-cep.service.yaml:28`
- GitLab API: `gitlab.com/api` em `docs/discovery/permissao-merge-por-caminho-2026-09.md:350`
- Google Chat: `chat.googleapis.com` em `poc/.contact-points.local.example:17`
- Google Gemini / Vertex AI: `aiplatform.googleapis.com` em `docs/relatorios/data/queries-tested-2026-Q2.jsonl:253`
- Iugu: `api.iugu.com` em `services/contabilizei-boletos.service.yaml:60`
- Jira / Confluence: `contabilizeicontabilidade.atlassian.net` em `services/abertura.service.yaml:64`
- Serpro: `serpro.gov.br` em `services/microsservico-gestao-enquadramento.service.yaml:45`
- Zendesk: `contabilizei.zendesk.com` em `services/abertura.service.yaml:60`, `contabilizei1637606740.zendesk.com` em `services/contabilizei-back-worker.service.yaml:23`

<!-- deps:auto:fim -->
