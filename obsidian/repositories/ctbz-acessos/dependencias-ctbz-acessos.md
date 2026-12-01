---
name: dependencias-ctbz-acessos
description: "Dependências do ctbz-acessos: o que ele consome (outros repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome, com o contrato e onde fica no código"
metadata:
  type: reference
tags:
  - dependencias
  - ctbz-acessos
repositorio: ctbz-acessos
---

# Dependências do ctbz-acessos

O que o `ctbz-acessos` consome e quem o consome (padrão em [[dependencias-entre-repositorios]]). As seções **Consome** e **Consumido por** são as confirmadas no código, uma linha por contrato; o **Levantamento automático**, no fim, traz os candidatos achados pela skill `sync-repo-dependencies`, a conferir.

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

Gerado em 2026-11-19 sobre `master` @ `467cf575` pela skill `sync-repo-dependencies`. São **candidatos**: o nome aparece no código, mas citar não prova o uso nem o sentido. Ao confirmar um no código, levar para Consome / Consumido por (acima), com o contrato e o arquivo.

### Repositórios que este cita

- `contabilizei-abertura` (20×): `.config/projetos-e-roles.json:14`, `reports/lista_devsecops_roles_owner_all_projects.csv:19`
- `contabilizei-impostos` (14×): `.config/projetos-e-roles.json:35`, `reports/lista_devsecops_roles_owner_all_projects.csv:53`
- `contabilizei-pagamentos` (11×): `.config/projetos-e-roles.json:47`, `reports/lista_devsecops_roles_owner_all_projects.csv:37`

### Repositórios que citam este

_Nenhum._

### Libs internas

_Nenhuma._

### Infra GCP (catálogo [[por-repositorio]], de 2026-10-09)

_Nenhum recurso do catálogo citado._

### Bancos e dados

_Nenhum driver ou dataset achado._

### Terceiros

- Google Workspace APIs: `google-api-python-client`

<!-- deps:auto:fim -->
