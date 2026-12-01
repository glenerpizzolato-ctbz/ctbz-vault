---
name: dependencias-contabilizei-crm-widget-window
description: "Dependências do contabilizei-crm-widget-window: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - contabilizei-crm-widget-window
repositorio: contabilizei-crm-widget-window
---

# Dependências do contabilizei-crm-widget-window

O que o `contabilizei-crm-widget-window` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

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

- [[_teste-e2e-plataforma-crm-indice|teste-e2e-plataforma-crm]] — testes E2E (Cypress) que dirigem o widget em stg pelos `data-testid` (`primary-btn`, `confirm-theme-button`, `confirm-subtheme-button`, `channel-btn`, `history-btn`, `attendance-button`, `tracked-link`, `title-ref`) e comparam os textos do bot com fixtures. Mudar texto de menu/mensagem ou `data-testid` quebra o E2E (ver [[e2e-criticos-canais]])

<!-- deps:auto:inicio (gerado por sync-repo-dependencies; não editar à mão) -->

## Levantamento automático

Gerado em 2026-11-19 sobre `develop` @ `3b5aab9` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

_Nenhum._

### Repositórios que citam este

_Nenhum._

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

- **Fila Cloud Tasks**: `certificado-digital`

### Bancos e dados

_Nenhum driver ou dataset achado._

### Terceiros

- Jira / Confluence: `contabilizeicontabilidade.atlassian.net` em `README.md:48`
- Mixpanel: `mixpanel-browser`
- Zendesk: `contabilizeics.zendesk.com` em `src/components/ZendeskMigration/constants/ticket-url.ts:4`, `contabilizeicssandbox.zendesk.com` em `src/components/ZendeskMigration/constants/ticket-url.ts:2`

<!-- deps:auto:fim -->
