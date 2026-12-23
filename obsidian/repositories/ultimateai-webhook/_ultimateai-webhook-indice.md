---
name: ultimateai-webhook-indice
description: "Índice de notas do repositório ultimateai-webhook: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - ultimateai-webhook
repositorio: ultimateai-webhook
caminho: ~/repositories/ultimateai-webhook
---

# ultimateai-webhook

Repositório em `~/repositories/ultimateai-webhook`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[eventos-de-erro-ultimate]] — como ler Technical Error x Action Failed no log para separar incidente da Zendesk de falha das nossas APIs
- [[alerta-webhook-ultimate-scanner]] — os 404 diários (82 por passada) do alerta "Webhook respondendo erro" eram de um scanner externo na URL antiga, não da Ultimate
- [[historico-mrs-ultimateai-webhook|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[dependencias-ultimateai-webhook|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[seguranca-allowlist-x-forwarded-for]] — achado P3 do Farol sobre a allowlist de IP pelo último item do X-Forwarded-For: por que está certo hoje (Cloud Run direto) e quando quebraria (atrás de LB)
- [[alertas-ultimateai-webhook|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
