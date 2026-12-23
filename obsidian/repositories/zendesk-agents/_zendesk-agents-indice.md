---
name: zendesk-agents-indice
description: "Índice de notas do repositório zendesk-agents: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - zendesk-agents
repositorio: zendesk-agents
caminho: ~/repositories/ctbz_experts_atendimento-canais_zendesk-agents
---

# zendesk-agents

Repositório em `~/repositories/ctbz_experts_atendimento-canais_zendesk-agents` (GitLab `ctbz/experts/atendimento-canais/zendesk-agents`). O projeto mudou de grupo: até 2026-09 ficava em `ctbz/atendimento/geral/zendesk-agents`, e o clone antigo `~/repositories/zendesk-agents` ainda aponta para lá, parado em `f4a9563` (2026-09-02); não usar como fonte (corrigido aqui em 2026-12-14). Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[visao-geral-zendesk-agents|Visão geral]] — o que faz, onde roda (GKE crm-dev/crm-prd), rotas, Pub/Sub, Firestore, como escolhe o agente pelo grupo do Zendesk (Concierge, NF, legado) e devolve os envelopes MESSAGE/ACTION; divergências do knowledge book
- [[copilot-actions|Copilot actions]] — as ações (emitir/cancelar/PDF de nota, recálculo de guia, recorrência, lote), os 4 gatilhos, fluxo ponta a ponta até o experts-nfs e de volta ao app, flags, histórico e como testar cada ação
- [[rodar-e-testar-zendesk-agents|Rodar e testar]] — instalação (token do registry), testes unitários/integração/e2e com o resultado real, emulador, como simular mensagem e disparar ações local e em dev
- [[armadilhas-zendesk-agents|Armadilhas]] — clone antigo, token do registry privado (npmrc temporário), emulador, flag `actions` na `ai_flag`, dicionário, sub fora do terraform, campo `tll`, Bruno desatualizado
- [[dependencias-zendesk-agents|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[alertas-zendesk-agents|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
