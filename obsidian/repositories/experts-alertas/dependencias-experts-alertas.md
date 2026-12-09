---
name: dependencias-experts-alertas
description: "Dependências do experts-alertas: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - experts-alertas
repositorio: experts-alertas
---

# Dependências do experts-alertas

O que o `experts-alertas` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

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

- Google Chat (incoming webhooks): `POST chat.googleapis.com/v1/spaces/<id>/messages?token&key`, em `src/internal/google-chat/google-chat.service.ts`; tokens por espaço via env `GOOGLE_CHAT_TOKEN_*`.

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

- `experts-service`: `POST /v1/feedback-hub-alerts` (Feedback Hub), em `src/infra/http-clients/experts-alerts/index.ts` (URL em `src/infra/config/{dev,prod}.ts`). Único tráfego real em prd (30 dias até 2026-12-08).
- `experts-twilio`: `POST /v1/feedback-hub-alerts`, em `src/infrastructure/http/client/experts-alertas/experts-alertas.http.ts` (`EXPERTS_ALERTAS_BASE_URL`). **Inativo**: repositório arquivado (`ctbz/experts/arquivo`, último commit em 2024-08-13, ainda com pipeline do Bitbucket), o serviço `experts-gateway-twilio` não existe no Cloud Run de `contabilizei-experts-prd` e as 48 chamadas de prd nos 30 dias até 2026-12-08 vieram todas com `axios/1.16.1`, a versão do lock do `experts-service` (o twilio usa `axios ^1.6.7`). Não precisa de ID token para o `run.invoker`.
- GCP Monitoring (`contabilizei-experts-prd`): canal `Google Chat Experts Alerts` (`webhook_tokenauth`) aponta para `/v1/google-alerts`; sem chamadas em 30 dias até 2026-12-08.
- `/v1/applicaton-alerts`: sem chamador achado no código nem tráfego em 30 dias (só a coleção `experts-bruno/experts-alertas`).

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-11-19 sobre `master` @ `01c39b3` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

_Nenhum._

### Repositórios que citam este

- `experts-twilio` (11×): `environments/.env-dev:45`, `environments/.env-local:41`, `environments/.env-prod:45`
- `experts-service` (2×): `src/infra/config/dev.ts:88`, `src/infra/config/prod.ts:90`
- `canais-adk` (1×): `docs/concierge-experts.md:483`
- Configuração, CI e documentação que citam este (gateway, configmaps, roles, diagramas, coleções): `atalhos`, `cnpj-alfanumerico`, `experts-bruno`, `experts-drawio`, `pipeline`

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

- **Cloud Run / function**: `experts-alertas`

### Bancos e dados

_Nenhum driver ou dataset achado._

### Terceiros

- Google Chat: `chat.googleapis.com` em `src/internal/google-chat/google-chat.service.ts:9`

<!-- deps:auto:fim -->
