---
name: emissor-whatsapp-reports-indice
description: "Índice de notas do repositório emissor-whatsapp-reports: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - emissor-whatsapp-reports
repositorio: emissor-whatsapp-reports
caminho: ~/repositories/emissor-whatsapp-reports
---

# emissor-whatsapp-reports

Repositório em `~/repositories/emissor-whatsapp-reports`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[build-e-teste|Build e teste]] — emissor-whatsapp-reports: clone local aponta para o Bitbucket (o atual é GitLab); build exige token npm e bundle prévio; imagem node:22-bookworm (Debian, por causa do Chrome)
- [[historico-mrs-emissor-whatsapp-reports|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[dependencias-emissor-whatsapp-reports|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[alertas-emissor-whatsapp-reports|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
