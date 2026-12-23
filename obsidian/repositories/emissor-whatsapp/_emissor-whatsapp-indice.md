---
name: emissor-whatsapp-indice
description: "Índice de notas do repositório emissor-whatsapp: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - emissor-whatsapp
repositorio: emissor-whatsapp
caminho: ~/repositories/emissor-whatsapp
---

# emissor-whatsapp

Repositório em `~/repositories/emissor-whatsapp`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[build-e-deploy|Build e deploy]] — emissor-whatsapp: código dos Cloud Run emissor-whatsapp e emissor-whatsapp-massivo; deploy era pelo Bitbucket Pipelines, hoje sem CI; 5 testes já falham
- [[dependencias-emissor-whatsapp|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[alertas-emissor-whatsapp|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
