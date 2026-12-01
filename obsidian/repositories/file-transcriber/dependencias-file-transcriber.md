---
name: dependencias-file-transcriber
description: "Dependências do file-transcriber: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - file-transcriber
repositorio: file-transcriber
---

# Dependências do file-transcriber

O que o `file-transcriber` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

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

_Nada confirmado ainda._

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

_Nada confirmado ainda._

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-11-19 sobre `fix/cve-node2shell` @ `91be2a1` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

_Nenhum._

### Repositórios que citam este

- `zendesk-agents` (12×): `src/consumers/ai-agent/transcription-result.consumer.ts:7`, `src/consumers/file-transcriber/file-transcription.worker.ts:4`, `src/consumers/index.ts:4`
- `monitoria-ia` (11×): `environments/.env.local:12`, `environments/.env.test:12`, `src/aggregator/usecases/aggregate/aggregate.stub.ts:7`
- Configuração, CI e documentação que citam este (gateway, configmaps, roles, diagramas, coleções): `cnpj-alfanumerico`, `pipeline`

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

- **Tópico**: `experts.assessor`, `file-transcriber.bcast.transcription`
- **Fila Cloud Tasks**: `file-transcriber-v2`
- **Cloud Run / function**: `file-transcriber`

### Bancos e dados

- Cloud Storage: `google-cloud-storage`
- Cloud Tasks: `google-cloud-tasks`
- Postgres: `psycopg2-binary`
- Pub/Sub: `google-cloud-pubsub`
- SQL (SQLAlchemy): `SQLAlchemy`, `sqlalchemy`, `sqlmodel`

### Terceiros

- LiteLLM (gateway de LLMs): `litellm`
- OpenAI: `openai`

<!-- deps:auto:fim -->
