---
name: zendeskapp-concierge-indice
description: "Índice de notas do repositório zendeskapp-concierge: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - zendeskapp-concierge
repositorio: zendeskapp-concierge
caminho: ~/repositories/zendeskapp-concierge
---

# zendeskapp-concierge

Repositório em `~/repositories/zendeskapp-concierge`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[visao-geral-zendeskapp-concierge]] — onde o app aparece, abas (Conversa, Central de Ações, Copibook), ações manuais e do copilot, regra de plano (só a tag plano:experts), cabeçalho com elegibilidade e procuração e-CAC, rotas do BFF por ação, Firestore e telemetria
- [[rodar-e-testar-zendeskapp-concierge]] — npm ci, vitest (1664 testes), lint, build, zcli apps:server no Zendesk de dev com JWT no localStorage e como exercitar cada ação
- [[dependencias-zendeskapp-concierge|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
