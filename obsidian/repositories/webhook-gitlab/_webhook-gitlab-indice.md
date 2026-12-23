---
name: webhook-gitlab-indice
description: "Índice de notas do repositório webhook-gitlab: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - webhook-gitlab
repositorio: webhook-gitlab
caminho: ~/repositories/webhook-gitlab
---

# webhook-gitlab

Repositório em `~/repositories/webhook-gitlab`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[historico-mrs-webhook-gitlab|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[dependencias-webhook-gitlab|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[seguranca-token-webhook|Token do webhook]] — validação do X-Gitlab-Token no /webhook e /reminder, secret em dev/prd e o achado fail-open do Farol (PRD-181366)
- [[alerta-mr-autor-gitlab-duo|Alerta de MR com Autor: GitLab Duo]] — o GitLab reenvia o evento de ready em nome do Duo (desde 2026-12-04); causa, evidências e correção
- [[alertas-webhook-gitlab|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
