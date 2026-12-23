---
name: visao-geral-poc-centralizador
description: "O que é o poc-centralizador (Centralizador): gera e publica no Grafana os dashboards e 2.666 regras de alerta da empresa a partir de YAML; validação de 2026-12-23, quando usar, situação dos serviços de Experts/Canais e armadilhas"
metadata:
  type: reference
tags:
  - poc-centralizador
  - observabilidade
  - grafana
repositorio: poc-centralizador
atualizado_em: 2026-12-23
---

# Centralizador: visão geral e quando usar

CLI em Kotlin que lê YAML (`services/`, `processes/`, `data-checks/`, `org.yaml`) e gera dashboards e alertas do Grafana. O merge na `master` publica na pasta `POC Centralizador` (`dfko75za3o2yoa`). Apesar do nome e do caminho (`fiscal-impostos/reforma-tributaria/poc`), **é produção**: 89% das regras de alerta da empresa saem daqui ([[grafana-mapa-alertas]]).

## Validação em 2026-12-23 (`f50310f9`)

- Testes: 1.028 do Kotlin e 55 do MCP passaram; as 99 últimas pipelines concluídas da `master` com sucesso.
- `generate-all` local, sem credencial: 208 serviços, 59 processos, 16 data checks, 380 dashboards e 283 bundles em ~4 s. 2 agregados são pulados sem credencial.
- 2.666 regras geradas = 2.666 regras na pasta do Grafana. Só a contagem foi comparada, não o conteúdo de cada uma.
- Não testado: publicação (preview de MR) e `health_snapshot` do MCP, que exigem credencial.

## Quando usar

- **Dashboard e alertas técnicos de um serviço** (5xx, latência, Pub/Sub, Cloud SQL, runtime): um `services/<svc>.service.yaml`.
- **Fluxo que cruza serviços**: `processes/<proc>.pre-process.yaml`.
- **Qualidade de dado no BigQuery**: `data-checks/`.
- **Consulta por IA** (dono, limiares, armadilhas de métrica): o MCP em `mcp/`; 5 das 6 tools não pedem credencial.
- **Não usar** para uptime (é o Uptime Kuma), nem editar pela tela uma regra dessa pasta: a republicação sobrescreve.

Quem mergeia: `services/`, `processes/`, `data-checks/` e `dimensions/` não exigem code owner, só pipeline verde; o resto exige (`.gitlab/CODEOWNERS`). Maior autor dos MRs recentes: `victor.menegusso`.

## Serviços de Experts e Canais

12 serviços estão no time `expert` com dashboard, mas **nenhuma regra de alerta** (`team=expert`: 0 no Grafana). As regras do time ficam na pasta Experts, criadas à mão ([[grafana-alertas-experts-canais]]).

| Situação em prd | Serviços |
| --- | --- |
| Emitem `http_server_request_duration_seconds` (painel HTTP funciona) | `bots-api`, `canais-adk`, `contato-service`, `email-service`, `experts-nfs`; `survey-service` também, mas não está no catálogo |
| Só `_milliseconds` (painel e alerta HTTP sem dado) | `experts-ms-nps`, `experts-service`, `ms-relatorio-faturamento`, `relacionamento-service`, `ticketing-service`, `zendesk-agents` |
| Runtime errado no YAML (`cloud-run`, mas roda no GKE) | `bots-api`, `zendesk-agents`, `relacionamento-service` |
| Nome errado no Cloud Run (o real é `canais-adk-prd`) | `canais-adk` |
| Fora do catálogo | `survey-service`, `atendimento-canais-admin`, `canais-certificado-digital`, `experts-api-gateway`, `experts-async-publisher`, `ultimateai-webhook`, `function-html-to-pdf`, `agent-eval` |

Runtime conferido por `run.googleapis.com/request_count` (nenhuma requisição em 24h) e por [[gke-workloads]]. Os comentários dos YAMLs que dizem que os cinco primeiros emitem `_milliseconds` estão velhos.

## Rodar localmente (não publica)

```sh
export JAVA_HOME=/usr/lib/jvm/java-1.21.0-openjdk-amd64   # o JAVA_HOME da máquina aponta para o 17
cd ~/repositories/poc-centralizador/poc
./gradlew test --max-workers=4                            # ~2 min na primeira vez
./gradlew -q :cli:installDist
cli/build/install/cli/bin/cli generate-all --out-dir /tmp/centralizador
```

`sync`, `apply-all` e `grafana-*` escrevem no Grafana: não rodar para testar.

## Armadilhas

- **Limiar inválido não falha**: `critical: "abc"` no `generate-alerts` sai com exit 0, só avisa no log e descarta as duas regras do SLI (warning e critical). Conferir "Candidatos pulados" no job.
- **Sem dado = OK**: o padrão é `noDataState: OK`; alerta sobre métrica que o serviço não emite nunca dispara. Conferir a métrica no Mimir antes.
- **`sem _seconds`**: o conserto no app Node é `OTEL_SEMCONV_STABILITY_OPT_IN=http` (`metric-gotchas.yaml`).
- **Grafana atrás do IAP**: o token de service account sozinho volta 401 de fora; para ler, usar o navegador logado.
