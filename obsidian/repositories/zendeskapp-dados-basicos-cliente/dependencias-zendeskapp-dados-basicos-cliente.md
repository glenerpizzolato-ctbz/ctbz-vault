---
name: dependencias-zendeskapp-dados-basicos-cliente
description: "Dependências do zendeskapp-dados-basicos-cliente: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - zendeskapp-dados-basicos-cliente
repositorio: zendeskapp-dados-basicos-cliente
---

# Dependências do zendeskapp-dados-basicos-cliente

O que o `zendeskapp-dados-basicos-cliente` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

## Consome

### Repositórios internos

- `atendimento-zendesk` (hub-eficiencia), via Kong `kong-config` com JWT do proxy do ZAF: `GET /api/v1/zendeskapps/hub-eficiencia/clientes/{cnpj}/resumo|credenciais|memoria|contas-bancarias?ticketId=`, `POST …/eventos`, `GET …/escopo` (MR !14) — `src/app/services/dadosClienteApi.ts`. Planejado (PRD-180706): `GET …/hub-eficiencia/tickets/{ticketId}/pendencias` e `GET /api/v1/zendeskapps/warnings-and-messages/tickets/{ticketId}/avisos?paraQuem=`.
- Versão antiga (Bitbucket): `relacionamento-service` `GET /especificidades/{idEmpresa}` e `/minuciosos/{idEmpresa}` pelo Kong legado (`relacionamento/zendesk/apps/api`).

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

Gerado em 2026-11-19 sobre `feat/PRD-103934` @ `199c38a` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

_Nenhum._

### Repositórios que citam este

_Nenhum._

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

_Nenhum recurso do catálogo citado._

### Bancos e dados

_Nenhum driver ou dataset achado._

### Terceiros

- Zendesk: `assets.zendesk.com` em `webpack.config.js:9`

<!-- deps:auto:fim -->
