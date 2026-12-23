---
name: grafana-mapa-alertas
description: "Mapa das 3.013 regras de alerta do Grafana em 2026-12-23: pastas, contact points e os serviços que cada um cobre, políticas de notificação, regras gerais pausadas e limites (noData, kube_*)"
metadata:
  type: reference
tags:
  - observabilidade
  - grafana
  - alertas
atualizado_em: 2026-12-23
---

# Mapa de alertas do Grafana

Retrato de 2026-12-23 de https://grafana.ctbz.com.br: **3.013 regras**, 131 pausadas, 23 pastas com regra. Detalhe das regras do time: [[grafana-alertas-experts-canais]]. Como um alerta vira incidente: [[abertura-automatica-ip-grafana]].

## Como está organizado

- **89% das regras (2.666) ficam na pasta `POC Centralizador`**, o padrão da empresa: um grupo de regras por serviço ou processo, quase sempre em par `[WARNING]`/`[CRITICAL]`, e um contact point por área.
- **O destino fica na própria regra.** Só 59 regras não têm contact point e caem nas políticas de notificação (abaixo).
- **Chat ou incidente**: o destino do tipo `opsgenie` vai para o JSM Ops, que pode abrir IP; `googlechat` só avisa.
- **Versionadas só as da pasta `POC Centralizador`**: saem dos YAMLs do [[visao-geral-poc-centralizador|poc-centralizador]] e são republicadas pelo CI, então edição pela tela se perde. As demais existem só no Grafana.

O que as regras medem (classificação aproximada, por título e query): erro/5xx 1.029, latência 799, fila/DLQ 460, CPU/memória 245, pod/restart 39, disponibilidade 15, uptime 10, outros 416.

## Pontos de atenção

- **O alerta geral de 5xx do Cloud Run está pausado** (`Alertas > Cloud Run - Porcentagem de requisições HTTP 5xx > 5% (P95)`), assim como os de CPU, memória e latência do Cloud Run, os de Cloud SQL e os do App Engine da mesma pasta. Serviço sem regra própria fica descoberto.
- **Falha de query costuma virar "normal"**: 2.721 regras usam `execErrState: OK` e 2.830 usam `noData: OK`. Uma regra quebrada, ou um serviço que parou de mandar métrica, não avisa.
- **Mimir não tem métrica `kube_*` dos namespaces de aplicação**, só do cluster de ferramentas (`grafana`, `mimir`, `loki`, `uptime-kuma`...). Alerta de pod de prd precisa do datasource `GCP (Stackdriver)`.

## Destinos e o que cada um recebe

Entre parênteses, a quantidade de regras do grupo.

### CTBZ-ALERT-POC-CENTRALIZADOR-CROSS-SELL ← POC Centralizador (728)

escritorio-virtual (428), plataforma-crosssell-simulador-ps (132), plataforma-crosssell-multibeneficios (112), plataforma-crosssell-planos-saude (32), plataforma-crosssell-central-documentos (8), process-cross-sell-multibeneficios (8), integracao-crm-hubspot (4), plataforma-crosssell-worker-mixpanel (4).

### CONTABIL_ALTA_PRIORIDADE ← POC Centralizador (579)

contabil-core-escrituracao (63), contabilizei-movimentacao-back (50), contabil-core-fechamento (47), contabil-integracao-bancaria-worker (46), contabil-integracao-bancaria-web (42), escrituracao-worker (38), contabil-pendencia-documental-web (33), contabil-core-worker (32), contabil-pendencia-documental-worker (31), contabil-core (29), contabilizei-aplicacao-financeira (25), contabil-fechamento-agendador (23), contabil-fechamento-worker (19), process-contabil-conciliacao-clientes-fornecedores (18), contabil-variacao-cambial (17), contabilizei-movimentacao-back-worker (15), conciliação de clientes e fornecedores (7), importação de extratos bancários (7), conciliação de lançamentos (4), process-caixa-extrato (4), process-encerramento-contabil (4), process-escrituracao (4), process-informes-rendimento (4), process-aplicacao-financeira (4), distribuição de lucros (4), process-pendencia-documental (4), movimentacao-web (4), contabil-dataflow-pipelines (1).

### CTBZ-ALERT-POC-CENTRALIZADOR-IMPOSTOS ← POC Centralizador (305)

process-sdc-saude-empresa (52), process-fator-r (38), process-geracao-darf-lp (30), process-transmissao-pgdas (24), process-transmissao-das (24), microservico-guia-darf-inss (22), contabilizei-impostos (21), process-darf-unificada (20), contabilizei-robos (11), microservico-historico-faturamento (6), microsservico-agrupamento-guias (6), process-geracao-tfe (4), process-verificacao-pagamento-federal (4), process-geracao-iss-lp (4), process-parcelamentos (4), process-recalculo-guias (4), microservico-caixa-postal-ecac (4), microsservico-audit-guias (2), microservico-das-avulsa (2), microsservico-tfe (2), microservico-iss (2), microservico-guias-das (2), microsservico-iss-sp (2), microservico-novos-clientes-fator-r (2), microsservico-parcelamento (2), orquestrador-integra-contador (2), microservico-pagamento-darf (2), microservico-pgdas (2), microsservico-comprovantes-pagamento-federal (2), microservico-baixa-das (2), faturamento-worker (1).

### Reforma Tributaria - health ← POC Centralizador (298)

gestao-creditos-ibs-cbs (90), apurador-ibs-cbs (48), cte-service (38), conciliador-ibs-cbs (35), codigos-tributarios (35), simulador-regime-tributario (12), transmissor-eventos-ibs-cbs (12), gestao-eventos-snh (10), motor-calculo-ibs-cbs (7), golden-test-codigos-tributarios (6), tax-radar (3), apurador-ibs-cbs-dados (2).

### CTBZ-ALERT-POC-CENTRALIZADOR-OBA ← POC Centralizador (168)

fopag-worker (24), folha-service (22), obrigacoes-service-esocial (20), obrigacoes-service-esocial-tombador (14), process-calculo-folha (8), obrigacoes-gateway-bardo (8), esocial-gateway (7), obrigacoes-service-defis (6), obrigacoes-service-reinf (6), process-dmed-anual (6), obrigacoes-service-dctfweb (6), process-finalizacao-folha (6), process-folha-pagamento (4), process-dctfweb-mensal (4), process-entrega-esocial (4), process-defis-anual (4), process-ficha-financeira-esocial (4), process-regularizacao-esocial (4), process-efd-reinf (4), contabilizei-bigdata-functions (2), crawler-dmed (2), obrigacoes-integracao-projeto-contabil (2), acesso-prefeitura (1).

### CRM ← POC Centralizador (157)

atendimento-zendesk-worker-desconexao (74), atendimento-zendesk-web (16), atendimento-zendesk-worker-encerramento-automatico (14), atendimento-zendesk-worker-dashboard-metricas (10), atendimento-zendesk-worker-painel-sync (9), atendimento-zendesk-worker-default (8), atendimento-zendesk-worker-webhooks (8), atendimento-zendesk-worker-tickets-eventos (6), atendimento-zendesk-worker-inativacao-empresas (6), atendimento-zendesk-worker-tickets (4), atendimento-zendesk-worker-painel-export (2).

### CTBZ-ALERT-POC-CENTRALIZADOR-NOTAS ← POC Centralizador (113)

importacao-notas-worker (18), emissor-notas-fiscais-cloudrun (12), contabilizei-nfe (12), process-importacao-notas-fiscais (8), emissor-notas-fiscais (8), controle-acesso-fiscal (6), contabilizei-back-worker (6), importacao-notas-worker-batch (6), eventos-nfse-nacional (5), supervisor-importacao-servico (4), importacao-comercio-worker (4), microservico-emissao-nfe (4), process-importar-nfe (4), microservice-importacao-nfse (4), process-emissao-nota-fiscal (2), notas-tomadas (2), microservico-consulta-nfe (2), process-auditar-notas (2), supervisor-importacao-servico-confirmacao (2), process-emitir-nfe (2).

### CTBZ-ALERT-POC-CENTRALIZADOR-DEVOPS ← POC Centralizador (75)

stack-observabilidade (32), cloud-sql-compartilhado (8), gitlab-ci (6), keycloak (6), kong-gateway (6), uptime-certificados (5), infra-vms (4), rede-gcp (4), gke-plataforma (4).

### CTBZ-ALERT-POC-CENTRALIZADOR-FINTECH ← POC Centralizador (70)

contabilizei-upsell (8), integracao-bs2 (6), fintech-extrato (6), integracao-cambio-contabilizei (6), fintech-crm (6), fintech-payments (6), integracao-bank-contabilizei (6), fintech-web (4), febraban-calendario (4), fintech-nota-fiscal (2), fintech-dock-webhooks-hub (2), fintech-onboarding (2), fintech-collections (2), fintech-cobrepj-cadastro-adiq (2), microsservico-pagamento-automatico (2), fintech-conciliacao (2), fintech-cerc (2), fintech-recebiveis (2).

### CTBZ-ALERT-POC-CENTRALIZADOR-ONBOARDING ← POC Centralizador (70)

plataforma-cadastro (26), abertura (12), sso (8), kyc-orchestrator (6), classificador-fiscal-cnae (4), mfa (4), contabilizei-central-documentos (4), contabilizei-elegibilidade-beneficio-fiscal (4), contabilizei-certificados (2).

### Fintech - OpsGenie ← Fintech (66)

fintech-tier1 (39), fintech-grupoc (15), Fintech (8), fintech-criticos (4).

### CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO ← POC Centralizador (54)

plataforma-web (30), process-engajamento-notas (8), canais-xp-worker (8), process-engajamento-impostos (4), process-engajamento-conciliacao (2), process-engajamento-parcelamento (2).

### CRM ← Atendimento (40)

contabilizei-crm-webhooks (17), crm-web (17), monitoria-ia-prompts (4), CRM (2).

### (policy) ← HML (31)

HML (31).

### EXPERTS ← Experts (29)

Experts (every 5m) (8), UltimateAI Jornada (every 1m) (6), Experts (every 1m) (5), UltimateAI Telefone (every 1m) (5), Email Service Envios (every 1m) (2), Experts (every 10m) (2), experts-nfs IP automático (1).

### CONTABIL_ALTA_PRIORIDADE ← Contabil (25)

conciliação de clientes e fornecedores (7), monitoramento noturno conciliação de clientes e fornecedores (4), fechamento-lancamento-logs (2), contabil-pubsub-consumidores (2), Monitoramento Diário Conciliação Automática (2), integracao-bancaria (2), caixa-extrato-logs (1), contabil-pendencia-documental (1), contabil-jdbc-logs (1), caixa-extrato (1), contabil-redis-logs (1), Memória de cálculo (1).

### Fintech - Google Chat ← Fintech (20)

fintech-rotas (14), fintech-criticos (4), Fintech (2).

### CTBZ-ALERT-POC-CENTRALIZADOR-SERVICOS-FINANCEIROS ← POC Centralizador (18)

recurring-card-core (14), contabilizei-pagamentos-cupom (4).

### Reforma Tributaria - health ← Reforma Tributaria (18)

Alerta (18).

### (policy) ← Alertas (14)

Cloud Run (4), Cloud SQL (3), App Engine (2), Kubernetes (2), Cloud Tasks (1), PubSub (1), Certificados (1).

### ATENDIMENTO CANAIS ← Experts (10)

UltimateAI Jornada (every 1m) (4), Experts (every 1m) (2), Experts (every 5m) (2), UltimateAI Telefone (every 1m) (1), OPSGENIE • Canais (1).

### GRAFANA_QA ← Alertas (9)

Outline (9).

### CTBZ-ALERT-POC-CENTRALIZADOR-CANAIS-XP ← POC Centralizador (8)

plataforma-central-rotinas (8).

### CTBZ-ALERT-POC-CENTRALIZADOR-ATENDIMENTO ← POC Centralizador (6)

contabilizei-crm-webhooks (4), process-atendimento-zendesk (2).

### Reforma Tributária ← Sandbox (6)

Reforma Tributária (5), Reforma Tributãrio (1).

### Radar Atendimento ← POC Centralizador (6)

atendimento-zendesk-worker-dashboard-metricas (6).

### (policy) ← Fintech (6)

Fintech (6).

### ALERTAS_GKE - DevOps ← DevOps (6)

Kubernetes (6).

### IA-PROCESSOS ← IA-Processos (5)

IA - processos - regra (5).

### ENGAJAMENTO ← Notas (5)

Novo Emissor V2 (5).

### ENGAJAMENTO Opsgenie ← Notas (5)

Novo Emissor V2 (5).

### ALERTAS_INFRA_DEVOPS ← Infraestrutura GCP (4)

VPC Access Connector (4).

### CTBZ-ALERT-POC-CENTRALIZADOR-AQUISICAO ← POC Centralizador (4)

microservico-cep (4).

### CTBZ-ALERT-POC-CENTRALIZADOR-APP ← POC Centralizador (4)

mobile-bff (4).

### INT_GRAFANA_DADOS ← Dados (4)

Dados24h (2), Alerta (1), Dados1h (1).

### DataEng - BigQuery ← Dados (4)

Alerta (4).

### ATENDIMENTO CANAIS - V2 ← Experts (3)

UltimateAI IP automático (every 1m) (2), experts-nfs IP automático (1).

### (policy) ← Obrigações (3)

Obrigacoes (3).

### TESTE ← Dados (3)

Dados1h (2), Alerta (1).

### Alerta de erros Dock  ← Banking BFF (2)

Banking (2).

### ENGAJAMENTO - TEST ← Notas (2)

Novo Emissor V2 (2).

### CONTABIL_ALTA_PRIORIDADE ← Sandbox (2)

contabil_sandbox (2).

### BILLING ← Billing (2)

billing (2).

### DataEng - Datastream ← Dados (2)

Alerta (2).

### GRAFANA_ENDPOINTS ← HML (2)

HML (2).

### (policy) ← Dados (2)

Dados24h (2).

### INDICADORES ← Alertas (1)

App Engine (1).

### FISCAL ← Fiscal (1)

Fiscal (1).

### ONDA 1 notas Mobile ← Banking BFF (1)

Banking (1).

### (policy) ← Sandbox (1)

contabil_sandbox (1).

### CTBZ-ALERT-POC-CENTRALIZADOR-JIRA-S1299 ← POC Centralizador (1)

obrigacoes-service-esocial (1).

### (policy) ← Billing (1)

billing (1).

### DataEng - Dataflow ← Dados (1)

Alerta (1).

### DataEng - Cloud Run ← Dados (1)

Alerta (1).

### FINTECH_BACK ← Fintech (1)

Fintech (1).

### FINTECH_ALERTAS ← Fintech (1)

Fintech (1).

### ENGAJAMENTO - TEST ← Impostos (1)

Engajamento Impostos (1).

### atendimento-canais - alert-monitor - dev ← Sandbox (1)

alert-monitor-teste (1).

### TESTE ← workshop (1)

workshop (1).

### CTBZ-ALERT-POC-CENTRALIZADOR-REFORMA-CADASTRO ← POC Centralizador (1)

codigos-tributarios (1).

### ENGAJAMENTO ← POC Centralizador (1)

Engajamento Notas (1).

### GChat - Teste Certificado (Thiago) ← Uptime Kuma (1)

Certificados (1).

### TESTE ← HML (1)

teste (1).

### CROSSSELL - OPSGENIE ← Crosssell (1)

crosssell-critical-routes (1).

### (policy) ← Impostos (1)

cloud-funtions-alerts (1).

### Henrique - Testes ← App Engine (1)

Teste (1).

## Atendimento, CRM e Engajamento: o que cada serviço tem

Áreas vizinhas a Canais. `atendimento-zendesk` e `contabilizei-crm-webhooks` avisam no canal `CRM`, não nos de Experts/Canais.

- **CRM > atendimento-zendesk-worker-default**: Backlog (num_undelivered_messages).
- **CTBZ-ALERT-POC-CENTRALIZADOR-ATENDIMENTO > process-atendimento-zendesk**: atendimento-zendesk: Atendimento Zendesk — Taxa de erro 5xx (crm-web).
- **CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO > process-engajamento-impostos**: engajamento-impostos: apdex-engajamento-impostos; engajamento-impostos: erro-50pct-v3-init; engajamento-impostos: erro-50pct-v4-init.
- **CRM > atendimento-zendesk-worker-painel-sync**: Saúde — Gestão da Carteira divergente do BigQuery; Gestão da Carteira com dados desatualizados (grupo horário > 2h); Hub com o grupo diário sem carga verificada há mais de 2 h; Hub com mais de 40 min de carga do grupo diário na última hora; Database painel_assessor acima do esperado; Database painel_assessor cresceu mais de 5 GB em 24 h; Hub: origem de tabela do grupo horário sem atualização há mais de 14 h; Hub: origem de tabela do grupo diário sem atualização há mais de 76 h.
- **CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO > process-engajamento-conciliacao**: engajamento-conciliacao: apdex-engajamento-conciliacao.
- **CRM > atendimento-zendesk-web**: CPU Utilization; Memory Utilization; Disk Utilization; Active Connections; Disponibilidade (24h); Latencia P95; Taxa Erro 5xx; Hub do Cliente: dados-acesso do /resumo com timeout ou erro acima de 5; Gestão da Carteira: aba com colunas da migration ausentes na réplica h.
- **CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO > plataforma-web**: Latencia P95; Taxa Erro 5xx.
- **CTBZ-ALERT-POC-CENTRALIZADOR-CANAIS-XP > plataforma-central-rotinas**: Latencia P95; Taxa Erro 5xx.
- **CRM > atendimento-zendesk-worker-dashboard-metricas**: Backlog (num_undelivered_messages); Aumento de tickets corrigidos pela conciliação Zendesk; Proporção crítica de tickets corrigidos pela conciliação Zendesk.
- **Radar Atendimento > atendimento-zendesk-worker-dashboard-metricas**: [INFO] Espera máxima acima de 1h30 (por esteira) — Atendimento Básico/; [INFO] TME acima de 40 min (por esteira) — Atendimento Básico/Padrão/M; [INFO] TMA acima de 35 min (por esteira) — Atendimento Básico/Padrão/M; [INFO] Recorte 12h — Atendimento Básico/Padrão/Multibenefícios (por es; [INFO] Recorte 17h — Atendimento Básico/Padrão/Multibenefícios (por es; [INFO] Recorte 22h (fechamento do dia) — Atendimento Básico/Padrão/Mul.
- **CRM > contabilizei-crm-webhooks**: Disponibilidade (24h); Latencia P95; Taxa Erro 5xx; Publish Errors (rate); Sem Mensagens Publicadas.
- **CRM > atendimento-zendesk-worker-tickets-eventos**: Backlog (num_undelivered_messages).
- **CRM > crm-web**: Latencia P95 — crm-web; Taxa Erro 5xx — crm-web; Publish Errors (rate) — crm-web · alteracao_empresa; Error Rate (%) — crm-web; Taxa Erro 5xx — crm-web · Simular Plano Saude V2; Lentidão sustentada — crm-web · Dados Basicos Empresa; Latencia P95 — crm-web · Informe Rendimentos - Restricoes; Taxa Erro 5xx — crm-web · Empresas - Inativar; Lentidão prolongada — crm-web · Dados Basicos Empresa.
- **CRM > atendimento-zendesk-worker-tickets**: Backlog (num_undelivered_messages).
- **CRM > atendimento-zendesk-worker-inativacao-empresas**: Idade da mensagem mais antiga (s); Inativação mensal de clientes não concluída no dia do disparo; Consulta de inativação falhando.
- **CRM > atendimento-zendesk-worker-painel-export**: Saúde — Exportação da Gestão da Carteira falhando.
- **CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO > process-engajamento-notas**: engajamento-notas: apdex-engajamento-notas; engajamento-notas: erro-50pct-emitir; engajamento-notas: erro-50pct-replicar; engajamento-notas: erro-50pct-feature-flag; engajamento-notas: erro-50pct-cindop; engajamento-notas: erro-50pct-versao-emissor; engajamento-notas: erro-50pct-trilhas-empresa.
- **CRM > atendimento-zendesk-worker-webhooks**: Backlog (num_undelivered_messages).
- **CRM > atendimento-zendesk-worker-desconexao**: Backlog (num_undelivered_messages); Taxa Erro 5xx; Latencia P95; Saúde — Experts — avisos preventivos atrasados (elegíveis sem aviso); Saúde — Experts — confirmação da pausa no tempo (15º min); Saúde — Experts — registros com grupo divergente (Zendesk × banco); Saúde — Experts — falha de cancelamento de pausa; Saúde — Experts — tickets travados em pausa (sem retorno/expiração/can; Saúde — BP — notificar: nenhum ciclo concluído nos últimos 12min; Saúde — BP — desconectar: nenhum ciclo concluído nos últimos 12min; Saúde — BP — atualizar-tickets: nenhum ciclo concluído nos últimos 12m; Saúde — BP — fechar-tickets: nenhum ciclo concluído nos últimos 12min; Saúde — Experts — notificar: nenhum ciclo concluído nos últimos 12min; Saúde — Experts — desconectar: nenhum ciclo concluído nos últimos 12mi; Saúde — Experts — fechar-tickets: nenhum ciclo concluído nos últimos 1; Saúde — BP — notificar: falha de ciclo detectada; Saúde — BP — desconectar: falha de ciclo detectada; Saúde — BP — atualizar-tickets: falha de ciclo detectada; Saúde — BP — fechar-tickets: falha de ciclo detectada; Saúde — Experts — notificar: falha de ciclo detectada; Saúde — Experts — desconectar: falha de ciclo detectada; Saúde — Experts — fechar-tickets: falha de ciclo detectada; Saúde — Experts — falha de entrega da Msg1 (aviso preventivo); Saúde — Experts — falha de entrega da Msg3 (redistribuição sem capacit; Saúde — Experts — falha parcial da pausa (Msg2/atualização Zendesk); Saúde — Experts — falha na consulta de capacity do guardião.
- **CRM > monitoria-ia-prompts**: Taxa de falha LLM por prompt — monitoria-ia; Proporção de schema_invalid por prompt — monitoria-ia; Reprocessamento órfão — monitoria-ia.
- **CTBZ-ALERT-POC-CENTRALIZADOR-ATENDIMENTO > contabilizei-crm-webhooks**: Latencia P95; Taxa Erro 5xx.
- **CRM > CRM**: Taxa de erros - Plataforma-crm-web; CloudTask Monitoria-IA-Executor - Fila Crescendo e Não Sendo Processad.
- **CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO > process-engajamento-parcelamento**: engajamento-parcelamento: apdex-engajamento-parcelamento.
- **CTBZ-ALERT-POC-CENTRALIZADOR-ENGAJAMENTO > canais-xp-worker**: Latencia P95; Taxa Erro 5xx.
- **CRM > atendimento-zendesk-worker-encerramento-automatico**: Backlog (num_undelivered_messages); Taxa Erro 5xx; Latencia P95.

## Políticas de notificação

Valem para as 59 regras sem contact point próprio. Raiz: `ALERTAS_GRAFANA`. São 22 rotas, entre elas:

| Se o label for | Vai para |
| --- | --- |
| `Team` = Experts | `EXPERTS` |
| `Team` = DevOps | `INDICADORES` (com `Nivel` = endpoints, `GRAFANA_ENDPOINTS`) |
| `Team` = dados / Obrigacoes / QA / Fintech / Fintech-dev | `DADOS` / `OBRIGACOES` / `GRAFANA_QA` / `FINTECH_BACK` / `FINTECH_DEV` |
| `job` = plataforma-mobile-bff, mobile-worker | `MOBILE` |
| `job` = escrituracao-worker / faturamento-worker / obrigacoes-worker | `CONTABIL` / `FATURAMENTO` / `OBRIGACOES` |
| `job` = fintech-web, integracao-bank-contabilizei | `FINTECH_ALERTAS` |
| `Uptimekuma` = certificates | `INDICADORES` |
| `alertname` de Cloud Run CPU, Memória ou 5xx | `Google Chat - SRE Bot Alert` |

Silêncios programados: `Aguardando`, `Mute 22:00-07:00 - CRM`, `jira-s1299-fora-janela-resumo`, `muted 20h - 08h`.

## Contact points que abrem caminho para IP (`opsgenie`)

`ATENDIMENTO CANAIS`, `ATENDIMENTO CANAIS - V2`, `CROSSSELL - OPSGENIE`, `CTBZ-ALERT-POC-CENTRALIZADOR-CROSS-SELL`, `CTBZ-ALERT-POC-CENTRALIZADOR-NOTAS` (também Google Chat), `ENGAJAMENTO Opsgenie`, `Fintech - OpsGenie`, `Test Opsgenie Alerta`.

## Como refazer

Com a sessão do navegador no Grafana (só leitura): `/api/v1/provisioning/alert-rules`, `/api/v1/provisioning/contact-points`, `/api/v1/provisioning/policies`, `/api/search?type=dash-folder` e `/api/datasources`. O histórico (`/api/v1/rules/history?ruleUID=`) é lento: consultar em janelas de 6 dias.
