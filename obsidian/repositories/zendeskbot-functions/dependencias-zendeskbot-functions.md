---
name: dependencias-zendeskbot-functions
description: "Dependências do zendeskbot-functions: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - zendeskbot-functions
repositorio: zendeskbot-functions
---

# Dependências do zendeskbot-functions

O que o `zendeskbot-functions` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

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

Gerado em 2026-11-19 sobre `fix/PRD-105752` @ `12e083a` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

_Nenhum._

### Repositórios que citam este

_Nenhum._

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

- **Cloud Run / function**: `check-numerical-answer`, `compare-values`, `multiply-two-string-values`, `return-element-at-index`, `return-list-property`, `validate-date`, `zendeskbot-conditional`, `zendeskbot-config`, `zendeskbot-delay`, `zendeskbot-loop`, `zendeskbot-parse-string-to-number`, `zendeskbot-request-delay`, `zendeskbot-validate-finantial-value`

### Bancos e dados

_Nenhum driver ou dataset achado._

### Terceiros

_Nenhum SDK ou host de terceiro achado._

<!-- deps:auto:fim -->
