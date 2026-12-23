---
name: plataforma-faturamento-worker-indice
description: "Índice de notas do repositório plataforma-faturamento-worker: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - plataforma-faturamento-worker
repositorio: plataforma-faturamento-worker
caminho: ~/repositories/plataforma-faturamento-worker
---

# plataforma-faturamento-worker

Repositório em `~/repositories/plataforma-faturamento-worker`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[envio-empresas-agrupamento-guias|Envio das empresas ao agrupamento de guias]] — quem vai para `agrupar-guias-empresa` por plano e regime, e a mudança de 22/10/2026 (antes só `EXPERT_ESSENCIAL`)
- [[dependencias-plataforma-faturamento-worker|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[alertas-plataforma-faturamento-worker|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
