---
name: sentinela-atendimento-indice
description: "Índice de notas do repositório sentinela-atendimento: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - sentinela-atendimento
repositorio: sentinela-atendimento
caminho: ~/repositories/sentinela-atendimento
---

# sentinela-atendimento

Repositório em `~/repositories/sentinela-atendimento` (GitLab `ctbz/inteligencia-artificial/atendimento/sentinela-atendimento`, branch `master`, do time de IA). Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[super-ouvidoria-tags-observabilidade]] — tags `sys_super_ouvidoria_*` que o Sentinela grava nos tickets (via "Web service") em cada etapa do funil da Super-Ouvidoria
- [[dependencias-sentinela-atendimento|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[alertas-sentinela-atendimento|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
