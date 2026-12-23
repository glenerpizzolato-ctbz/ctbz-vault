---
name: relacionamento-service-indice
description: "Índice de notas do repositório relacionamento-service: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - relacionamento-service
repositorio: relacionamento-service
caminho: ~/repositories/relacionamento-service
---

# relacionamento-service

Repositório em `~/repositories/relacionamento-service`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[dependencias-relacionamento-service|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[latencia-e-acesso-interno|Latência e acesso interno]] — URL interna sem porta, como medir a latência pelos logs (sem VPN) e os percentis de 30/11 a 07/12/2026
- [[alertas-relacionamento-service|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
