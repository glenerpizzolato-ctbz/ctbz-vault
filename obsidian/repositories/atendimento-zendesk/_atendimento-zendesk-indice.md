---
name: atendimento-zendesk-indice
description: "Índice de notas do repositório atendimento-zendesk: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - atendimento-zendesk
repositorio: atendimento-zendesk
caminho: ~/repositories/atendimento-zendesk
---

# atendimento-zendesk

Repositório em `~/repositories/atendimento-zendesk`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[testes-e2e-avisos-mensagens]] — testar em dev a API de Avisos e Mensagens: chamada pelo Kong, massa (tickets por plano, processo de 16 dígitos nas tags, base do alcance no painel_assessor) e pré-requisitos
- [[avisos-mensagens-alcance-x-exibicao]] — exibição no ticket (crm-web, tem cidade) x contagem de alcance (base do painel-assessor, sem cidade/processo/ramo/certificadora); armadilha do "não é" com dado ausente
- [[avisos-mensagens-cache-frio-grupos-guardioes]] — erro na primeira entrada ao carregar grupos/guardiões: cache frio por pod (8 pods) leva 48-60s, acima dos ~30s do proxy do ZAF
- [[install-local]] — install numa worktree (pnpm 9.15.9 do Dockerfile + token do registry privado), testes com cobertura de um módulo só e o e2e que sobe o WebModule
- [[corujao-fila-noturna-experts]] — crons `transf-hub-corujao`/`transf-corujao-default`/`exp-expediente-extend` (módulo transferencia-atendimento): critérios, tags e horários
- [[categoria-plano-autenticacao-whatsapp]] — valores do enum `categoriaPlano` no endpoint de autenticação basico-padrao do WhatsApp, como o plano do CRM é normalizado como o statusBot e o quantidadeEmpresas são calculados e o histórico da área OUVIDORIA (removida em 2026-11)
- [[contagem-processos-abertura-por-telefone]] — contagem de processos de abertura por telefone do bot (rota da abertura pelo telefone do sócio) e por que dá zero (SOCI Finalizado ou telefone do sócio gravado errado no cadastro)
- [[api-gateway-bots-whatsapp]] (em `apis/`) — como chamar a `autenticacao/basico-padrao` pelo gateway (`/atendimento/zendesk/bots/whatsapp/fluxo/interacao`) com a `x-api-key` da `zendeskbot-config`
- [[deploy-dev-e-prd]] — como subir em dev (merge na `develop`, pipeline manual com `DEPLOY=true`, jobs service-account → migrations → helm) e em prd; a doc oficial é o README do repo
- [[armadilhas-pipeline-e-tabelas-oficiais]] — teste com mês fixo que quebrou a pipeline e códigos legados de natureza jurídica
- [[testes-em-worktree]] — como rodar jest/eslint/prettier numa worktree sem `node_modules` (symlink para o checkout principal) e as suítes que já falham no master; cobertura de 100% em branches exigida no job test do MR
- [[testes-e2e-remocao-templates-meta]] — E2E em dev da remoção de templates na Meta ao inativar (PRD-182439): rotas pelo Kong com JWT, massa pela rota de criação, conferência na Graph API e no banco, armadilha do pod antigo no rollout
- [[terraform-na-pipeline]] — o repo não usa Terraform (tópicos criados à mão, audit log mostra quem criou); se um dia usar: habilitar TERRAFORM_RESOURCES_ENABLED no repo do DevOps e a armadilha do GCLOUD_PROJECT_TERRAFORM em atendimento-canais x tópicos no contabilizei-crm
- [[uso-de-llm-openai]] — onde o repo usa LLM (OpenAI gpt-4o-mini via LangChain): classificação de tema/subtema, encerramento automático e resumo de atendimento
- [[monitor-mensagens-sistema-indisponivel]] — monitor que loga quando o cliente recebe mensagem de erro do bot: só textos fixos e case-sensitive (pegou só 1 das 5 variantes de 2026-11-03); linhas NotificarAgente* como fonte completa
- [[historico-mrs-atendimento-zendesk|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[alerta-grafana-agregador-conversa]] — alerta do Grafana "agregador-conversa-sub • atendimento-zendesk": qual subscription ele mede (não confundir com a do lote), padrão do lote noturno, mensagem em loop sem ack (~600 s) e a troca para idade da mensagem > 45 min em 11/11/2026
- [[teste-evento-hubspot-whatsapp-ativo]] — como validar ponta a ponta o evento whatsapp_ativo do HubSpot: caminho envio → status → worker → hubspot-proxy, containers de log, BigQuery (dataflow, metadados STRING), os 5 assinantes do tópico de status e os tokens dos portais
- [[whatsapp-ativo-fora-do-horario-comercial|WhatsApp ativo fora do horário comercial]] — `debounceToBusinessHour` segura o envio por retentativa até segunda 9h, mas a validade de 24h conta do `criado_em` e a resposta deixa de ser ligada ao ativo (15/08 sábado: 2 respondidas contra ~4 mil)
- [[whatsapp-ativo-telefone-internacional|WhatsApp ativo e telefone internacional]] — validação aceita qualquer DDI, mas o envio à Sunshine usa `formatarTelefoneBrasileiro` (null para não-BR), então internacional não sai
- [[whatsapp-ativo-validacao-telefone-x-empresa|WhatsApp ativo: telefone x empresa]] — não há validação de que o telefone de destino pertence ao CNPJ: só formato do telefone e situação/plano da empresa; o link ativo é o único que usa telefone do cadastro
- [[tags-ouvidoria-whatsapp-ultimate]] — de onde vêm as tags de ouvidoria no WhatsApp: `sys_grupo_bot_ouvidoria` do roteamento de tema (Bank "Reclamação/Elogio"), `_ouvidoria_exp` só do Feedback Experts, `sys_direcionado_ouvidoria_exp` de gatilho; como ler o log da Ultimate pela API do dashboard
- [[roteamento-n1-ativacao-soci]] — origem do `statusJira` no fluxo de processos do bot WhatsApp (telefone do sócio → empresa da Abertura → `ProcessoAbertura.status` no Datastore, sincronizado do Jira pelo `JiraSyncService`); o `ticketing-service` não entra no roteamento
- [[testar-optout-whatsapp-ativo-dev]] — testar o opt-out do ativo em dev: envio pelo gateway heimdall (Kong de dev com token vencido), telefone de teste `+5555996981032` e as manifestações dele no contato-service (alternar por UPDATE, sem INSERT), templates com nps/csat, status e logs do worker
- [[whatsapp-ativo-finalidade-optout]] — como o ativo decide a finalidade do opt-out (optoutPurpose > squad SURVEY/categoria NPS-WORKER_CSAT > categoria Meta) e consulta o contato-service
- [[chave-meta-graph-api]] — secrets da Meta (Graph API x Sunshine): a chave da Sunshine remove template na Meta (DELETE por nome, validado em dev; listagem fica em cache), o token da Graph de dev não tem WABA atribuída; passo a passo para atribuir a WABA ao usuário de sistema; ⚠️ banco de dev tem os mesmos ids do de prd (inativar em dev pode apagar template de prd); uso de template pelo `template_analytics`
- [[concierge-atendimento-zendesk]] — módulo concierge (BFF do zendeskapp-concierge): rotas actions/consultor, guard sem verificação de assinatura, repasses para zendesk-agents, experts-nfs (proxy aberto `experts-nfs/*`), experts-service, aida-memoria e bots-api, telemetria no Pub/Sub e como testar (jest focado, Bruno, JWT)
- [[dependencias-atendimento-zendesk|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[plano-api-avisos|Plano da API de Avisos e Mensagens]] — artefato do PRD-179459: regras de destinatários em OU de E, persistência em JSONB, contrato REST e motor único de regras
- [[fontes-dados-cliente]] — de onde vem cada dado do cliente (crm-web, plataforma, Zendesk para 1 cliente; BigQuery `saude_empresa`/`dw_contabilizeiapp.Empresa` para a base), clients prontos e lacunas (natureza, tipo de contrato, certificadora); fontes das tabelas oficiais de CNAE, natureza jurídica (Base dos Dados no BigQuery) e municípios; sócios (nome, CPF, telefone, e-mail) em `dw_contabilizeiapp.Socio`
- [[atendimento-zendesk-avisos-architecture|Aplicativo Zendesk - Mensagens e Avisos - Back ADR]] — artefato de arquitetura do módulo warnings-and-messages; fonte versionada em docs/zendeskapps/warnings-and-messages (ADR-006)
- [[plano-pendencias-cliente|Plano da API de pendências do cliente]] — artefato do PRD-180705: de onde sai cada uma das 22 pendências (cliente_resumo, dim_empresa_inativa, Central de Rotinas) e diferenças do pedido
- [[pendencias-incompletas-central-rotinas]] — por que as pendências saem `completo=false` ("uma das fontes não respondeu"): timeout de 2,5 s e 500 da Central de Rotinas, ~2/3 das consultas em dev e ~2% em prd
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[alertas-atendimento-zendesk|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
