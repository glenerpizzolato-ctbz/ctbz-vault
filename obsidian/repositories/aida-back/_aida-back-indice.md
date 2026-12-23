---
name: aida-back-indice
description: "Índice de notas do repositório aida-back: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - aida-back
repositorio: aida-back
caminho: ~/repositories/aida-back
---

# aida-back

Repositório em `~/repositories/aida-back`. O projeto migrou para o GitLab, `ctbz/inteligencia-artificial/atendimento/aida-back` (branch `master`); o Bitbucket antigo (`contabilizei-ninjas`) não recebe mais commits, e o clone local ainda tem o Bitbucket como `origin` e o GitLab como remote `gitlab` (usar `gitlab/master`). Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[dependencias-aida-back|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-atendimento-off|Atendimento OFF]] — papel do aida-back no OFF (temas, temperatura, pré-checks, Jarvis), chamado por HTTP pelo contador-inteligente-off
- [[concierge-e-copilot-aida-back|Concierge e copilot]] — fluxo da mensagem ON, ai_flag (autopilot x copilot), estratégias (Default/Jarvis, ADK, Copilot Experts legado e canais-adk), regra plano → fluxo, concierge vindo da Ultimate, envio automático, rotas, filas e flags
- [[rodar-e-testar-aida-back|Rodar e testar]] — uv + Python 3.12, .env, subir_local.py, Redis sem senha, testes (3131 passed no módulo concierge em 2026-12-14) e como testar cada fluxo do concierge/copilot
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[alertas-aida-back|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
