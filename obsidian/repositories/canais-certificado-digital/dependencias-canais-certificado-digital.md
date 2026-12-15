---
name: dependencias-canais-certificado-digital
description: "Dependências do canais-certificado-digital: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - canais-certificado-digital
repositorio: canais-certificado-digital
---

# Dependências do canais-certificado-digital

O que o `canais-certificado-digital` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato. O levantamento automático (bloco da skill `sync-repo-dependencies`) ainda não foi gerado para este repositório.

## Consome

### Repositórios internos

- `plataforma-monolito` (contabilizeiapp): `GET {MONOLITO_BASE_URL}/empresa/auth/cnpj?auth_token=&cnpj=` (validade do CD, certificadora, `categoriaPlano`, sócio responsável) — por `src/certificado-digital/certificado/*.client.ts` e `src/certificado-digital/emissao/cadastro-empresa/`
- `contabilizei-certificados` (App Engine, HMAC `CONTABILIZEI` com `SSO_APP_ID`/`SSO_APP_SECRET`): `GET /v2/jornada/{cnpj}/status`, `GET /v2/biometria/consultar/{cpf}`, `GET /v2/biometria/consultar-soluti/{cpf}`, `POST /v2/entrevista/atendimento-expresso/iniciar/{cnpj}` (destrutiva), `POST /v2/aquisicao/iniciar-solicitacao` (cria o pedido com a senha) — por `src/certificado-digital/jornada/`, `emissao/biometria/`, `emissao/fila-expressa/`, `emissao/solicitacao/`

### Libs internas

- `@contabilizei-private/pino-logger` (logger com redact de `senha`, `cpf`, `rg`, `authorization`) — `src/shared/logger/`

### Infra GCP

- Pub/Sub no `atendimento-canais-dev/prd` (publica, não cria): `canais-certificado-digital.bcast.webview.link-gerado`, `canais-certificado-digital.bcast.webview.senha-enviada`, `canais-certificado-digital.bcast.pedido.status-alterado`, payload `{cnpj, token_id, session_id}` — `src/certificado-digital/emissao/aviso-webview/`, `src/certificado-digital/acompanhamento/`
- Redis `atendimento-canais-redis` (BullMQ do acompanhamento e cenário de teste) — `src/shared/redis/`

### Bancos e dados

- Firestore database `aida-memoria` no projeto `aida-stg`/`aida-prd` (o mesmo que o canais-adk lê para a memória do cliente): coleções próprias `cd_webview_tokens`, `cd_travas_cnpj`, `cd_idempotencia` — `src/certificado-digital/emissao/webview-link/webview-link.client.ts` (`DATABASE_ID`), `emissao/trava-cnpj/`, `emissao/idempotencia/`

### Terceiros

- Soluti e Certisign, só indiretamente pelo contabilizei-certificados.

## Consumido por

Quem consome os contratos deste repositório; a revisão de MRs confere se o diff quebra algum deles.

- `canais-adk` (appId `canais-adk`, segredo `CERTIFICADO_DIGITAL_SSO_SECRET` na pipeline dele): `GET /v1/cd/{cnpj}/contexto`, `GET /v1/cd/{cnpj}/biometria`, `POST /v1/cd/{cnpj}/fila-expressa`, `POST /v1/cd/{cnpj}/webview-link` (com `X-Session-Id`), `GET /v1/cd/{cnpj}/webview-link/{tokenId}` — por `src/infra/clients/certificado-digital/certificado-digital.client.ts`; tipa a tabela de decisão pelos enums `JORNADA_STATUS`, `PENDENCIA_TIPOS`, `TIPOS_ATENDIMENTO`
- `webviews-frontend` (navegador do cliente, host público): `GET /v1/cd/webview-link/verificar` e `POST /v1/cd/webview-link/consumir` com `Bearer <token>`, chaveando por `error.code` (segundo o README; repo não conferido)
- `zendesk-agents`: consome os três tópicos `canais-certificado-digital.bcast.*` (subscriptions no Terraform dele, `terraform/{dev,prd}/pubsub.certificado-digital.tf`, segundo o README; não conferido no código dele)
