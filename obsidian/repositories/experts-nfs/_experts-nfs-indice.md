---
name: experts-nfs-indice
description: "Índice de notas do repositório experts-nfs: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - experts-nfs
repositorio: experts-nfs
caminho: ~/repositories/experts-nfs
---

# experts-nfs

Repositório em `~/repositories/experts-nfs`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[build-e-validacao-local]] — instalar deps privadas, buildar a imagem e validar o Prisma em dev
- [[historico-mrs-experts-nfs|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[concierge-experts-nfs]] — o que o experts-nfs faz pelo concierge: elegibilidade v3 (cache Redis 1 h, DELETE invalida; não olha plano nem procuração), rotas de NF usadas pelo app via proxy do BFF, emissão/cancelamento pelo zendesk-agents, vitest (3125 testes) e Bruno
- [[dependencias-experts-nfs|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[dead-letter-pubsub]] — DLQ sem assinatura (descarta tudo), por que, o 409 do espelho NFEXP e o que fazer
- [[validar-saidas-de-rede]] — rotas de leitura para validar PDF (html-to-pdf), saída para App Engine e para hosts públicos via Kong depois de mudar egress/ingress
- [[rastrear-emissao-por-ticket]] — quais tickets tiveram emissão com erro numa janela (log do guard de idempotência com `origemId`) e o que aconteceu depois (`nota_fiscal.origem_id`)
- [[testar-aviso-nf-recorrente-dev]] — E2E do aviso de NF recorrente rodando a branch local contra dev (o `deploy-dev` de MR falha por falta de imagem), com proxy para o telefone de teste
- [[alertas-experts-nfs|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
