---
name: performance-indice
description: "Evidências para o ciclo de performance/promoção: segurança, IA, ajuda a outros times, entregas, incidentes, processo, qualidade e liderança"
metadata:
  type: reference
tags:
  - performance-indice
---

# Evidências de performance

Fonte da verdade das evidências para o ciclo de performance e promoção: tudo que eu fiz e que mostra impacto além do esperado. Os agentes registram aqui **automaticamente, sem perguntar**, assim que algo relevante acontece numa sessão.

## Como usar

- **Registrar:** criar `itens/AAAA-MM-DD-<slug>.md` (data da entrega/ocorrência) com o front-matter abaixo e as seções `Contexto`, `O que fiz`, `Resultado` e `Evidências`, e adicionar a linha na seção da categoria principal neste índice (mais recente primeiro).
- **Mesmo tema, nova ocorrência:** enriquecer a nota existente (nova data em `Resultado`/`Evidências`, `atualizado_em`) em vez de criar outra.
- **Resultado com número sempre que houver:** clientes afetados, tempo economizado, chamados evitados, custo, cobertura. Nunca inventar: sem dado, descrever o efeito qualitativo.
- **Evidências linkáveis:** wikilinks das notas do vault (PRD, PRC, incidente, repositório), links de Jira/MR/post-mortem e quem foi ajudado (time/squad, não dados de clientes).
- **Na hora da avaliação:** filtrar por `periodo` em [[performance.base|Tabela filtrável]] e montar o texto a partir das notas.

## Front-matter

```yaml
name: <slug>
description: "<uma linha>"
metadata:
  type: project
tags:
  - performance
titulo: "<título>"
data: AAAA-MM-DD
periodo: AAAAQDn
categorias: [<uma ou mais do vocabulário>]
impacto: alto | medio
fontes: ["[[PRD-xxxxx]]", "[[nota]]"]
```

## Vocabulário

- **categorias:** `seguranca` (vulnerabilidades, CVEs, riscos de dados/autenticação descobertos ou corrigidos); `ia` (uso bem pensado de IA: produtos com LLM, skills/automações com agentes, avaliação de modelos); `outros-times` (soluções, contribuições ou investigações para outras squads); `entrega` (entregas de impacto de negócio: produtos, fluxos, migrações); `incidente` (participação e solução de incidentes, IPs, post-mortems, levantamento de afetados); `processo` (padrões, playbooks e processos criados para o time); `qualidade` (confiabilidade, observabilidade, débito técnico, custo); `lideranca` (condução de iniciativas, mentoria, compartilhamento de conhecimento).
- **impacto:** `alto` (afeta clientes/negócio ou vários times), `medio` (afeta o time ou um fluxo).
- **periodo:** `AAAAQDn` (quadrimestre: QD1 = jan–abr, QD2 = mai–ago, QD3 = set–dez), igual às [[_prds-indice|PRDs]].

## Entregas relevantes

Visão de portfólio: os produtos e projetos que eu criei ou conduzi, agrupados por frente, com período, tamanho e as evidências de cada um. É o ponto de partida para o texto da avaliação; o detalhe fica nas notas de [[#Evidências]]. Volume de commits contado em 2026-12-17 (meus / total do repositório); demandas = cards no épico do vault.

### Produtos com IA

- **Monitoria com IA** (`monitoria-ia`, abr/2025 a jan/2026): análise comportamental dos atendimentos com LLM, transcrição de arquivos, refino de prompts e custo por label na Vertex. 719 de 1.532 commits do repositório (~47%); épico [[PRD-109054]] (15 demandas). → [[2025-08-07-monitoria-ia]]
- **Copilot (Concierge) do Zendesk para Experts** (~10 meses, jun/2025 a mar/2026, `aida-back`, `zendesk-agents`, `zendeskapp-concierge`): funções de IA próprias de Experts (impostos, guias, agenda, XML/XLSX), embeddings, envio automático de respostas com validador (RAGAS, guardrails), análise de semelhança, expansão para a carteira e troca de modelo. Maior épico do vault: [[PRD-114331]] (109 demandas); 485 commits no `aida-back`, 315 no `zendesk-agents` e 150 no `zendeskapp-concierge`. → [[2025-08-05-copilot-experts]], [[2025-12-22-copilot-envio-automatico-validador]], [[2025-10-10-copilot-acrs-qualidade]], [[2026-03-06-copilot-semelhanca-carteira-modelo]], [[2025-08-26-copilot-lib-vulneravel]]
- **Módulo de ações do Copilot (primeiras versões)** (2026QD1): o Copilot deixou de só responder e passou a sugerir e executar ações; a primeira foi a emissão de NF (aceite/recusa no front, tool, callback, deduplicação), base para cancelamento ([[PRD-132689]]) e agendamento ([[PRD-132690]]). Épico [[PRD-132126]] (18 demandas). → [[2026-03-12-copilot-acoes-emissao-nf]]
- **Encerramento automático de atendimentos com IA** (2025QD1, Experts). → [[2025-03-31-encerramento-automatico-ia]]

### Canais de atendimento (WhatsApp, URA e Zendesk)

- **Migração do atendimento Experts da Twilio para o Zendesk, com SSO** (2024QD3, épico [[PRD-78056]], 8 demandas). → [[2024-12-09-migracao-twilio-zendesk-sso]]
- **Autoatendimento na URA do WhatsApp**: NF para o exterior automática, documentos e informe de rendimentos, bloqueio de não autenticados, URA do Plano Médicos e fim da escolha de área. → [[2024-12-27-nf-exterior-ura]], [[2025-02-07-autoatendimento-documentos-informe]], [[2024-07-23-bloqueio-nao-autenticados-ura]], [[2026-01-08-ura-plano-medicos]], [[2026-09-17-remocao-escolha-area-ura]]
- **Clientes inativos no WhatsApp do Zendesk** (2026QD3, [[PRD-153607]], 10 demandas) e **segmentação N1 Ativação / N2 Onboarding** (2026QD2). → [[2026-09-17-clientes-inativos-whatsapp]], [[2026-07-14-segmentacao-wpp-n1-n2]]
- **Pesquisas nativas com WhatsApp Flows e CSAT com contenção de transbordo** (2026QD2–QD3, [[PRD-159101]] e [[PRD-147775]], 10 demandas cada). → [[2026-08-07-pesquisas-whatsapp-flows]], [[2026-09-29-csat-transbordo-contencao]]
- Base: 841 commits no `atendimento-zendesk` e 181 no `zendeskapp-whatsapp-ativo` (jul/2024 a dez/2026).

### Notificações de impostos

- **WhatsApp ativo e e-mail de guias para Experts** (2025QD1, [[PRD-101120]]). → [[2025-04-01-ativo-guias-imposto-experts]]
- **Agrupamento de guias**: migração para o GCP de canais, redesenho da notificação num serviço novo criado por mim (`agrupamento-guias-service`), extensão para o plano BP e separação SN/LP, opt-out por contato e recategorização do aviso do Experts para Utility na Meta (~R$ 61 mil/ano). 575 de 1.449 commits do `microsservico-agrupamento-guias`. → [[2026-12-18-recategorizacao-template-agrupamento-utility]], [[2026-07-22-migracao-agrupamento-guias-gcp]], [[2026-10-15-agrupamento-guias-service-redesenho]], [[2026-10-29-agrupamento-guias-bp]], [[2026-10-08-opt-out-notificacoes-impostos]]
- **Explicação proativa da variação do DAS** (2026QD2, [[PRD-142386]], 30 demandas). → [[2026-08-21-explicacao-proativa-das]]

### Autosserviço para o negócio

- **`atendimento-canais-admin`** (desde mai/2026, 337 de 2.392 commits): templates ricos de WhatsApp, dashboards, tela de e-mail adotada por outros times, telefone internacional e sustentação guiada de PRCs. → [[2026-09-22-autosservico-admin-templates]], [[2026-12-16-sustentacao-casos-numero-internacional]]
- **Cadastro de Avisos e Mensagens**: motor de regras e API, telas no design system e o app `zendeskapp-warnings-and-messages`, criado por mim (2026QD3). → [[2026-11-27-api-avisos-e-mensagens]], [[2026-11-30-telas-avisos-e-mensagens]], [[2026-12-14-aviso-procuracao-concierge-e2e]]
- **API de pendências do cliente por ticket** (Painel do Assessor e Central de Rotinas). → [[2026-12-07-api-pendencias-cliente]]

### Adequações de plataforma

- **CNPJ alfanumérico** (2026QD2, [[PRD-147635]], 17 demandas). → [[2026-05-22-cnpj-alfanumerico]]

### Ferramentas e conhecimento do time (IA aplicada ao desenvolvimento)

- **BahCode** (`ide-bahcode`, desde out/2026, 746 commits): ambiente de trabalho com agentes, com fila priorizada (Nexts), varredura diária de oportunidades (Opportunities), auto-approve de MRs com revisão por IA e o fluxo de MR automatizado. → [[2026-11-06-nexts-fila-priorizada]], [[2026-11-05-opportunities-scan]], [[2026-11-04-auto-approve-mrs]], [[2026-11-04-skills-fluxo-desenvolvimento]], [[2026-11-30-gasto-ia-por-funcionalidade]]
- **Vault de conhecimento e skills corporativas**: playbooks de PRC, catálogo GCP, dependências entre repositórios e skills de diagnóstico (bots, incidentes, notificações). → [[2026-11-04-vault-conhecimento-time]], [[2026-08-24-playbooks-prc]], [[2026-10-09-skill-catalogo-gcp]], [[2026-11-19-mapa-dependencias-repositorios]], [[2026-10-27-skills-diagnostico-teste-bots]]

## Evidências

### Segurança

- [[2026-12-17-ingress-internal-experts-functions|experts-functions: ingress das functions restrito a tráfego interno (Segurança P1)]] — 2026QD3, impacto medio
- [[2026-12-14-kong-bots-api-permissoes-por-consumer|Kong do bots-api: permissões por consumer e regressão pelo tráfego real]] — 2026QD3, impacto medio
- [[2026-12-09-bola-consultas-agrupamento-guias|microsservico-agrupamento-guias: consultas por empresa restritas ao chamador (Farol P2, BOLA)]] — 2026QD3, impacto medio
- [[2026-12-10-mass-assignment-rotas-mortas-agrupamento-guias|microsservico-agrupamento-guias: mass assignment resolvido removendo rotas sem consumidor (Farol P3)]] — 2026QD3, impacto medio
- [[2026-12-09-bots-api-jwt-sem-assinatura|bots-api: JWT forjado aceito nas rotas /bff (Farol P2 crítico)]] — 2026QD3, impacto alto
- [[2026-12-08-experts-alertas-rotas-anonimas-tokens|experts-alertas: rotas anônimas e erro 500 vazando tokens do Google Chat (Farol P1)]] — 2026QD3, impacto medio
- [[2026-12-04-token-servidor-log-crm-web-dev|Token server-to-server do crm-web em texto puro no log de dev]] — 2026QD3, impacto medio
- [[2026-11-27-rotas-pubsub-abertas-agrupamento|Rotas /pubsub abertas no microsservico-agrupamento-guias (Farol P0)]] — 2026QD3, impacto alto
- [[2026-12-08-webhook-gitlab-fail-closed|webhook-gitlab: /webhook fail-closed e três achados do Farol (P1, P2, P3)]] — 2026QD3, impacto médio
- [[2026-11-26-segredo-jwt-zendesk-apps|Riscos no segredo do JWT dos apps Zendesk (dev = prd, vazamento no log do deploy)]] — 2026QD3, impacto alto
- [[2026-11-13-permissoes-auditoria-email|Permissões por operação e auditoria na área de e-mail do admin]] — 2026QD3, impacto medio
- [[2026-11-06-autoria-auditoria-troca-assessor|Gap de integridade na auditoria de troca de assessor (experts-service)]] — 2026QD3, impacto alto
- [[2026-10-30-cve-node2shell|Coordenação da correção da CVE-2026-111497 (node2shell)]] — 2026QD3, impacto alto
- [[2026-10-30-remocao-servicos-expostos|Remoção de serviços Cloud Run esquecidos e expostos na internet]] — 2026QD3, impacto alto
- [[2025-08-26-copilot-lib-vulneravel|Remoção de biblioteca com possível vulnerabilidade no Copilot]] — 2025QD2, impacto medio
- [[2024-07-23-bloqueio-nao-autenticados-ura|Bloqueio de atendimento a clientes não autenticados na URA do WhatsApp]] — 2024QD2, impacto alto

### IA

- [[2026-11-30-gasto-ia-por-funcionalidade|Gasto com IA por funcionalidade (MRs, features, abas)]] — 2026QD3, impacto medio
- [[2026-11-27-skill-investigar-notificacoes-guias|Diagnóstico por CNPJ das notificações de guias não recebidas (skill analyze-company-tax-notifications)]] — 2026QD3, impacto medio
- [[2026-11-24-skill-analyze-activation-drop|Diagnóstico automatizado do drop de tickets de Ativação (skill analyze-activation-drop)]] — 2026QD3, impacto medio
- [[2026-09-29-csat-transbordo-contencao|CSAT Transbordo: regras de contenção e tickets travados]] — 2026QD3, impacto alto (inclui a skill `analyze-csat-overflow`, que achou a causa do PRC-155098)
- [[2026-11-16-testes-e2e-roteamento-n1-ativacao|Testes E2E do roteamento N1 Ativação por SOCI conduzidos com IA]] — 2026QD3, impacto medio
- [[2026-11-16-relatorio-notificacoes-dia-15|Relatório automatizado das notificações do agrupamento (dia 15)]] — 2026QD3, impacto medio
- [[2026-11-06-nexts-fila-priorizada|Fila do que fazer a seguir priorizada por IA (Nexts)]] — 2026QD3, impacto medio
- [[2026-11-05-opportunities-scan|Varredura diária com IA de oportunidades de melhoria (Opportunities)]] — 2026QD3, impacto medio
- [[2026-11-04-auto-approve-mrs|Auto-approve de MRs do time com revisão por IA e regras restritivas]] — 2026QD3, impacto medio
- [[2026-11-04-skills-fluxo-desenvolvimento|Automação do fluxo de MR com IA (skills mr, comentario, pipe)]] — 2026QD3, impacto medio
- [[2026-11-03-skill-analyze-ultimate-errors|Levantamento de clientes afetados por incidente (skill analyze-ultimate-errors)]] — 2026QD3, impacto alto
- [[2026-10-27-skills-diagnostico-teste-bots|Skills de diagnóstico e teste dos bots de WhatsApp]] — 2026QD3, impacto medio
- [[2026-10-09-skill-catalogo-gcp|Catálogo GCP automatizado com IA (skill sync-gcp-catalog)]] — 2026QD3, impacto alto
- [[2026-10-09-skill-prds-vault|Sincronização das demandas do vault com o Jira (skill sync-prds-vault)]] — 2026QD3, impacto medio
- [[2026-03-12-copilot-acoes-emissao-nf|Módulo de ações do Copilot: emissão de NF sugerida por IA]] — 2026QD1, impacto alto
- [[2026-03-06-copilot-semelhanca-carteira-modelo|Copilot: análise de semelhança, expansão para a carteira e troca de modelo]] — 2026QD1, impacto medio
- [[2025-12-22-copilot-envio-automatico-validador|Envio automático de respostas do Copilot com validador de IA]] — 2025QD3, impacto alto
- [[2025-10-10-copilot-acrs-qualidade|ACRs de qualidade das respostas do Copilot]] — 2025QD3, impacto medio
- [[2025-08-07-monitoria-ia|Monitoria de atendimentos com IA]] — 2025QD2, impacto alto
- [[2025-08-05-copilot-experts|Copilot do Zendesk adaptado para o atendimento Experts]] — 2025QD2, impacto alto
- [[2025-03-31-encerramento-automatico-ia|Encerramento automático de atendimentos com IA (Experts)]] — 2025QD1, impacto alto

### Outros times

- [[2026-12-01-email-atendimento-cadastro-duplicado-zendesk|Cliente sem e-mail do atendimento: cadastro duplicado no Zendesk (~540 tickets/mês)]] — 2026QD3, impacto alto
- [[2026-10-30-pipeline-central-gen2|Correções na pipeline central de devops (DEPLOY_FROM_MR, Go, gen2)]] — 2026QD3, impacto medio
- [[2026-10-30-ouvidoria-desidratacao|Desidratação da Ouvidoria e menu da Super Ouvidoria]] — 2026QD3, impacto medio
- [[2026-05-04-telefone-ativacao|Padronização do telefone na Ativação (outro time)]] — 2026QD2, impacto medio

### Entregas

- [[2026-12-16-sustentacao-casos-numero-internacional|Sustentação guiada no admin: número internacional com auditoria imutável]] — 2026QD3, impacto medio
- [[2026-12-14-aviso-procuracao-concierge-e2e|Aviso de procuração a vencer no Concierge: entrega validada E2E em dev e correção de confiabilidade]] — 2026QD3, impacto alto
- [[2026-12-11-remocao-templates-inativos-meta|Templates de WhatsApp inativados removidos da Meta (limite de 6.000 da WABA)]] — 2026QD3, impacto alto
- [[2026-12-07-api-pendencias-cliente|API de pendências do cliente por ticket (Painel do Assessor + Central de Rotinas)]] — 2026QD3, impacto alto
- [[2026-11-30-telas-avisos-e-mensagens|Telas do Cadastro de Avisos e Mensagens: conformidade com o design system e E2E]] — 2026QD3, impacto alto
- [[2026-11-27-api-avisos-e-mensagens|API do Cadastro de Avisos e Mensagens (motor de regras, consulta por ticket e alcance)]] — 2026QD3, impacto alto
- [[2026-10-29-agrupamento-guias-bp|Agrupamento de guias para o plano BP (e separação Experts SN/LP)]] — 2026QD3, impacto alto
- [[2026-10-15-agrupamento-guias-service-redesenho|Redesenho da notificação do agrupamento de guias (agrupamento-guias-service)]] — 2026QD3, impacto alto
- [[2026-10-08-opt-out-notificacoes-impostos|Opt-out de notificações de impostos por contato (WhatsApp e e-mail)]] — 2026QD3, impacto alto
- [[2026-09-29-csat-transbordo-contencao|CSAT Transbordo: regras de contenção e tickets travados]] — 2026QD3, impacto alto
- [[2026-09-22-autosservico-admin-templates|Autosserviço para o negócio: atendimento-canais-admin e templates ricos]] — 2026QD3, impacto medio (tela de e-mail adotada por outros times, 2026-11-11)
- [[2026-09-17-clientes-inativos-whatsapp|Atendimento de clientes inativos no WhatsApp do Zendesk]] — 2026QD3, impacto alto
- [[2026-09-17-remocao-escolha-area-ura|Remoção da escolha "Contabilidade/Bank/Corretora" na URA]] — 2026QD3, impacto medio
- [[2026-08-21-explicacao-proativa-das|Explicação proativa da variação de impostos (DAS)]] — 2026QD2, impacto alto
- [[2026-08-07-pesquisas-whatsapp-flows|Pesquisas nativas com WhatsApp Flows]] — 2026QD2, impacto alto
- [[2026-07-22-migracao-agrupamento-guias-gcp|Migração do ms-agrupamento-guias para o GCP de atendimento-canais]] — 2026QD2, impacto alto
- [[2026-07-14-segmentacao-wpp-n1-n2|Segmentação dos fluxos de WhatsApp Expert: N1 Ativação e N2 Onboarding]] — 2026QD2, impacto medio
- [[2026-05-22-cnpj-alfanumerico|Adequação ao CNPJ alfanumérico]] — 2026QD2, impacto alto
- [[2026-01-08-ura-plano-medicos|Nova URA multibenefícios para o Plano Médicos]] — 2026QD1, impacto medio
- [[2025-04-01-ativo-guias-imposto-experts|WhatsApp ativo e e-mail de guias de imposto para Experts]] — 2025QD1, impacto alto
- [[2025-02-19-sinalizacao-clientes-criticos-zendesk|Sinalização de clientes complexos ou críticos no Zendesk]] — 2025QD1, impacto medio
- [[2025-02-07-autoatendimento-documentos-informe|Autoatendimento na URA: documentos e informe de rendimentos]] — 2025QD1, impacto medio
- [[2024-12-27-nf-exterior-ura|Emissão automática de NF para o exterior pela URA]] — 2024QD3, impacto alto
- [[2024-12-09-migracao-twilio-zendesk-sso|Migração do atendimento Experts da Twilio para o Zendesk, com SSO]] — 2024QD3, impacto alto
- [[2024-07-15-holerite-por-email|Envio de holerite por e-mail]] — 2024QD2, impacto medio

### Incidentes

- [[2026-12-11-incidente-waf-crm-web-chatbots|Incidente de WAF no crm-web: diagnóstico e levantamento das 302 conversas travadas nos chatbots]] — 2026QD3, impacto alto
- [[2026-12-09-regressao-bot-basico-sem-jira|Regressão no bot main: Básico sem Jira de abertura recebendo 'número não cadastrado' (PRC-156728)]] — 2026QD3, impacto alto
- [[2026-12-07-queda-canais-admin-429|Queda do atendimento-canais-admin em prd (429) diagnosticada e recuperada em ~17 min]] — 2026QD3, impacto alto
- [[2026-11-10-concorrencia-consumer-guias|Correção do atraso nas notificações de guias após rajada de 63 mil mensagens (experts-service)]] — 2026QD3, impacto medio
- [[2026-11-09-retentativa-validacao-email|E-mails perdidos no restart do Cloud SQL: causa raiz e retentativa na validação do email-service]] — 2026QD3, impacto alto
- [[2026-11-03-incidente-ip-4361-ultimate|Incidente IP-4361 nos bots de WhatsApp: diagnóstico e post-mortem]] — 2026QD3, impacto alto
- [[2026-10-28-incidente-deploy-experts-functions|Incidente no deploy de prd do experts-functions e regressão do html-to-pdf]] — 2026QD3, impacto alto
- [[2026-10-28-acrs-notificacoes-qd3|Análise de ACRs de notificações e e-mail (QD3/2026)]] — 2026QD3, impacto medio
- [[2026-04-23-acr-retentativas-ativo|ACR: excesso de retentativas no envio de ativo]] — 2026QD1, impacto medio
- [[2025-12-19-tickets-retidos-corujao|Tickets retidos na transição Corujão → Default]] — 2025QD3, impacto medio

### Processo

- [[2026-12-11-prevencao-prcs-opportunities|Prevenção de PRCs: de resolver rápido para evitar o chamado (3 oportunidades do Opportunities)]] — 2026QD3, impacto medio
- [[2026-11-13-mapa-retorno-ativo-ultimate|Mapa do retorno de ativo nos bots da Ultimate e brecha de plano]] — 2026QD3, impacto medio
- [[2026-10-29-padrao-rotina-deploy|Padrão de rotina separada para o deploy (cycle time)]] — 2026QD3, impacto medio
- [[2026-10-15-padrao-pubsub|Padrão de nomenclatura de Pub/Sub do time]] — 2026QD3, impacto medio
- [[2026-10-01-aviso-mrs-nao-revisados|Aviso automático de MRs não revisados]] — 2026QD3, impacto medio
- [[2026-08-24-playbooks-prc|Base de playbooks de PRC (uma nota por problema)]] — 2026QD2, impacto alto
- [[2026-11-19-mapa-dependencias-repositorios|Mapa de dependências entre repositórios no vault, mantido pelos agentes]] — 2026QD3, impacto medio

### Qualidade

- [[2026-12-21-experts-em-abertura-ativacao-bp|Experts em abertura caindo na IA de Ativação BP: causa, correção e E2E em prd no mesmo dia (PRC-157804)]] — 2026QD3, impacto alto
- [[2026-12-18-recategorizacao-template-agrupamento-utility|Aviso de guias do Experts recategorizado de Marketing para Utility na Meta (~R$ 61 mil/ano)]] — 2026QD3, impacto alto
- [[2026-12-17-pipeline-atendimento-canais-admin|Pipeline do atendimento-canais-admin mais rápida e com log legível]] — 2026QD3, impacto medio
- [[2026-12-15-inativo-telefone-internacional-e2e|Inativo com telefone internacional: correção validada e2e em prd e bug de loop no Count achado]] — 2026QD3, impacto medio
- [[2026-11-26-e2e-critico-canais-fale-conosco|E2E crítico do Canais de volta à regressão (75% → 100% dos críticos ALTA em stg)]] — 2026QD3, impacto medio
- [[2026-11-25-alertas-e-duplicatas-holerite|Fim do holerite em dobro e alertas do envio de holerite por e-mail]] — 2026QD3, impacto alto
- [[2026-11-13-iss-agrupamento-casos-de-borda|ISS no agrupamento: casos de borda por município e ordem de deploy]] — 2026QD3, impacto alto
- [[2026-11-11-ativo-fim-de-semana-agrupamento|WhatsApp do agrupamento em fim de semana perde o vínculo com a resposta do cliente]] — 2026QD3, impacto medio
- [[2026-11-11-limpeza-alertas-canais|Limpeza dos alertas ruidosos da Engenharia Canais (critério, 4 alertas, padrão)]] — 2026QD3, impacto alto
- [[2026-11-06-alerta-pubsub-falso-positivo|Alerta de Pub/Sub do experts-prd sem falso-positivo]] — 2026QD3, impacto medio
- [[2026-11-03-padroes-sonar-pipeline|Padrões de diagnóstico de Sonar e pipeline]] — 2026QD3, impacto medio

### Liderança

- [[2026-12-14-mapeamento-ecossistema-concierge|Mapeamento do ecossistema Concierge e Copilot validado no código, com achados de segurança]] — 2026QD3, impacto medio
- [[2026-12-10-doc-fluxo-agrupamento-guias|Documentação do fluxo completo do agrupamento de guias]] — 2026QD3, impacto medio
- [[2026-11-04-vault-conhecimento-time|Base de conhecimento do time no vault, com skills corporativas]] — 2026QD3, impacto medio
