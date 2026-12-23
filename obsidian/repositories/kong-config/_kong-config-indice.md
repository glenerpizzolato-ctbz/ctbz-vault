---
name: kong-config-indice
description: "Índice de notas do repositório kong-config: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - kong-config
repositorio: kong-config
caminho: ~/repositories/kong-config
---

# kong-config

Repositório em `~/repositories/kong-config`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[testar-permissoes-por-consumer]] — regressão das permissões por consumer (skill `test-kong-consumer-permissions`) e armadilhas: deploy de prd manual, `x-kong-route-matched` ausente em prd, log sem nome de rota
- [[dependencias-kong-config|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[historico-mrs-kong-config|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[alertas-kong-config|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
