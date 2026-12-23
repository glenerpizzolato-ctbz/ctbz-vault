---
name: atendimento-canais-admin-indice
description: "Índice de notas do repositório atendimento-canais-admin: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - atendimento-canais-admin
repositorio: atendimento-canais-admin
caminho: ~/repositories/atendimento-canais-admin
---

# atendimento-canais-admin

Repositório em `~/repositories/atendimento-canais-admin`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[api-flags-bots|API de flags dos bots]] — rotas /api/bots/flags (CNPJ, lote, export), Bearer JWT do Keycloak copiado do admin (302 sem token), chave bots.flags + escopo de tag, 502 para erro da bots-api
- [[build-e-deploy|Build e deploy]] — antigo canais-bff; build local exige token do registry npm; build.sh faz deploy público sem --project (criou serviço avulso no aida-stg); Terraform próprio só para recursos do admin, permissões da SA em projetos ficam no vault-roleset
- [[dashboard-email-bigquery|Dashboard de e-mail (BigQuery)]] — envios do email-service por dia/template/aplicação/status no trusted do CDC; uma consulta por janela com filtros em memória, maximumBytesBilled, séries do Recharts por índice; routeTree só regenera no build
- [[dashboard-agrupamento-guias-bigquery|Dashboard Agrupamento de Guias e BigQuery]] — tabelas de dw_ms_agrupamento_guias, item_grupo_guia com pares repetidos e órfãos, armadilhas de rodar check/testes em worktree; front não leva coleção Bruno
- [[memoria-local-vite-e-vitest|Memória local: vite dev e vitest]] — vitest vmThreads com vmMemoryLimit por worker em 20 núcleos chega a ~10 GB num processo; pkill -f "vite dev" não casa (é vite.js dev) e deixa vites duplicados nas portas seguintes
- [[envio-teste-template-email|Envio de teste de template de e-mail]] — aviso fixo pós-criação (SMTP da HubSpot quebra HTML que o preview mostra certo) e atalho `?enviar=<templateId>` na tela de envios
- [[historico-mrs-atendimento-canais-admin|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[optout-tela-contato]] — como a tela de contato grava e consulta opt-out no contato-service (POST /optouts, /optouts/batch em pedaços de 100 e /optouts/search em pedaços de 1000)
- [[queda-429-instancia-unica-2026-12-07|Queda por 429 com instância única (07/12/2026)]] — Cloud Run de prd com max 1 instância; importação por agente travou o event loop (CPU 100%) e tudo virou 429; diagnóstico por logs/métricas e recuperação re-executando o cloudrun-deploy-prd (gcloud pessoal não tem permissão)
- [[pipeline-tempo-atendimento-canais-admin|Tempo da pipeline]] — test-vitest de 11–16 min no caminho crítico; node em vmThreads corta 14–32% da suíte; config da pipeline no custom do repo pipeline
- [[plano-uptime-kuma]] — plano para monitorar o admin de prd no Uptime Kuma sem expor rota: healthz fechado (!261), Kong com key-auth e consumer do Kuma, depois fechar o Cloud Run. Artefato com diagramas e opções: [[uptime-kuma-canais-admin]]
- [[auditoria|Auditoria]] — onde fica a trilha (coleção `auditoria` no Firestore `canais-admin` + stdout) e a tela `/admin/auditoria`
- [[sustentacao-casos-numero-internacional|Sustentação: casos guiados e número internacional]] — aba Sustentação × Sustentação (Interno), regras do Caso 1, aplicação com ticket e nota interna, auditoria AUD-xxxxxx só em Configurações › Auditoria, chaves sustentacao.casos + uma por caso (sem separar abrir/aplicar); tela direta /sustentacao/telefone-internacional (PRD-183207); `npm run dev` sem clique por import de node:async_hooks no browser (corrigido)
- [[sustentacao-zendesk-merge-usuarios|Merge de usuários da Zendesk (Sustentação)]] — achar a auditoria do merge no Cloud Logging, motivo do 422 descartado pelo aplicarMerge, 422 em prod por `external_id` no duplicado (limpar e mesclar pela API), sem_simulacao por token já gasto, e o 422 transitório
- [[status-template-email|Status de template de e-mail]] — ativar/inativar templates, listagem por situação, bloqueio de envio com template inativo (o email-service só recusa no worker, após o 201) e as permissões por operação da área de e-mail; como montar o E2E local (.env aponta para o email-service de prd, perfis de permissão, override do Firestore, SMTP de dev quebrado)
- [[dependencias-atendimento-canais-admin|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[alertas-atendimento-canais-admin|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
