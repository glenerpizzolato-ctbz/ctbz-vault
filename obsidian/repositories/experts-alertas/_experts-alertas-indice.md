---
name: experts-alertas-indice
description: "Índice de notas do repositório experts-alertas: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - experts-alertas
repositorio: experts-alertas
caminho: ~/repositories/experts-alertas
---

# experts-alertas

Repositório em `~/repositories/experts-alertas`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[dependencias-experts-alertas|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[seguranca-rotas-anonimas-prd-181363|Segurança: rotas anônimas e vazamento de tokens (PRD-181363)]] — chamadores, tráfego real, deploy pelo repo `pipeline`, clone desatualizado e armadilhas da rotação
- [[historico-mrs-experts-alertas|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[alertas-experts-alertas|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
