---
name: uptime-kuma-monitores
description: "Todos os 225 monitores do Uptime Kuma por área (alvo e disponibilidade em 30 dias), como refazer a lista pelo Mimir sem login e a relação com os alertas do Grafana"
metadata:
  type: reference
tags:
  - observabilidade
  - uptime-kuma
  - monitoramento
atualizado_em: 2026-12-23
---

# Monitores do Uptime Kuma

Retrato de 2026-12-23: **225 monitores** e 22 grupos. Como cadastrar um novo: [[uptime-kuma-monitorar-servico]]. O que falta para Experts e Canais: [[grafana-alertas-experts-canais]].

## Como refazer este mapa

A tela do Kuma pede login de edição, mas as métricas dele vão para o Mimir. No Explore do Grafana (datasource `Mimir (Prometheus)`):

- `monitor_status`: um item por monitor (`monitor_name`, `monitor_type`, `monitor_url`). Valores: 1 no ar, 0 fora, 2 pendente, 3 manutenção.
- `avg_over_time((monitor_status == bool 1)[30d:5m])`: disponibilidade aproximada (amostra a cada 5 min).
- Também há `monitor_response_time`, `monitor_cert_days_remaining` e `monitor_cert_is_valid`.

Cuidado: `monitor_url` pode trazer token na query. Aqui ficam só o host e o caminho.

## O que este mapa não mostra

- **Para onde cada monitor avisa**, intervalo, tentativas, tags e a qual grupo pertence: isso não vai para a métrica. Só com login.
- A divisão por área abaixo é pelo prefixo do nome, não pelo grupo do Kuma.

## Relação com o Grafana

Só três regras do Grafana usam `monitor_status`: `[CRITICAL] Uptime — monitor do DevOps fora do ar`, `[CRITICAL] Uptime Kuma — métricas pararam de chegar` (ambas no canal de DevOps) e `Outline - Status da Instância Down` (`GRAFANA_QA`). **Nenhuma cobre os monitores de Experts e Canais**: o aviso deles depende só da notificação configurada no Kuma. Como a métrica está no Mimir, o time pode criar uma regra própria na pasta Experts.

## A cadastrar (Experts e Canais)

Kong em três MRs do kong-config, um por serviço ([!798](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/798), [!799](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/799) e [!800](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/800)), em prd desde 2026-12-23; falta testar as rotas com chave (VPN). Chamado aberto em 2026-12-23: [EC-1799](https://contabilizeicontabilidade.atlassian.net/browse/EC-1799). O cadastro é por chamado ao SRE, depois do deploy de prd e do teste com a chave. As chaves dos consumers do Kuma estão no Passbolt (salvas pelo Glener em 2026-12-23) e nas variáveis `DECK_UPTIME_KUMA_TO_<SERVIÇO>` do kong-config, escopo prd.

| Serviço | Alvo | Kong |
| --- | --- | --- |
| [[alertas-contato-service\|contato-service]] | `api-gateway.ctbz.prd/contato-service/healthz` | consumer já existe |
| [[alertas-survey-service\|survey-service]] | `api-gateway.ctbz.prd/survey-service/healthz` | em prd (!798) |
| [[alertas-microsservico-agrupamento-guias\|microsservico-agrupamento-guias]] | `api-gateway.ctbz.prd/agrupamento-guias/actuator/health` | em prd (!799) |
| [[alertas-meta-webhooks\|meta-webhooks]] | `api-gateway.ctbz.prd/meta-webhooks/livez` | em prd (!800) |

## Dashboard no Grafana

[Uptime Monitor](https://grafana.ctbz.com.br/d/efygdbqowi9dsf/uptime-monitor) (pasta DevOps): estado, tempo de resposta e disponibilidade de cada monitor, com filtro por nome. Mostra as métricas que o Kuma exporta; é só visualização, não avisa ninguém. Monitor novo deve aparecer sozinho no filtro.

## Status pages

- `/status/experts`: MS NPS, Experts Service, Ticketing, Relacionamento, MS Relatório Faturamento, Bots API, Zendesk Agents e Email Service.
- `/status/canais`: gateway do CRM, Atendimento Zendesk e Zendesk. O `Engenharia Canais - Atendimento Canais Admin` existe, mas não aparece em nenhuma das duas.

## Monitores por área

### Experts e Canais (9)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Engenharia Canais - Atendimento Canais Admin | http | `api-gateway.ctbz.prd/atendimento-canais-admin/api/healthz` | 100.00% |
| Experts - Bots API | json-query | `api-gateway.ctbz.prd/bots-api/healthz` | 99.95% |
| Experts - Email Service | json-query | `api-gateway.ctbz.prd/email-service/healthz` | 100.00% |
| Experts - Experts Service | json-query | `api-gateway.ctbz.prd/experts-service/healthz` | 99.96% |
| Experts - MS NPS | json-query | `api-gateway.ctbz.prd/ms-nps/healthz` | 99.96% |
| Experts - MS Relatório Faturamento | json-query | `api-gateway.ctbz.prd/ms-relatorio-faturamento/healthz` | 99.96% |
| Experts - Relacionamento Service | json-query | `api-gateway.ctbz.prd/relacionamento-service/api/healthz` | 99.94% |
| Experts - Ticketing Service | json-query | `api-gateway.ctbz.prd/ticketing-service/healthz` | 99.99% |
| Experts - Zendesk Agents | json-query | `api-gateway.ctbz.prd/zendesk-agents/healthz` | 100.00% |

### CRM e Zendesk (6)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| CRM - Atendimento | keyword | `atendimento.ctbz.com.br/gateway/health/status/ready` | 100.00% |
| CRM - Atendimento Zendesk | json-query | `api-gateway.ctbz.prd/zendesk/api/v1/healthz` | 100.00% |
| CRM - Consulta Tickets Zendesk | http | `contabilizei.zendesk.com/api/v2/tickets/22332764` | 100.00% |
| CRM - CRM Web | json-query | `api-gateway.ctbz.prd/crm-web/crm/rest/public/health` | 99.90% |
| CRM - Usuários Zendesk | http | `contabilizei.zendesk.com/api/v2/users/697485973` | 99.96% |
| Zendesk | http | `contabilizei.zendesk.com/agent` | 100.00% |

### AIDA (3)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| AIDA - Jira API | http | `contabilizeicontabilidade.atlassian.net/rest/api/2/issue/createmeta` | 100.00% |
| AIDA - Keycloak API | http | `entrar.ctbz.com.br/realms/ctbz/protocol/openid-connect/token` | 100.00% |
| AIDA - Pinecone API | http | `aida-jarvis-50d6c5f.svc.northamerica-northeast1-gcp.pinecone.io/vectors/list` | 100.00% |

### App Contabilizei e SSO (25)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| App - Canais XP Empresa Benefício | http | `app.contabilizei.com.br/canais-xp/rest/empresa-beneficio` | 100.00% |
| App - Core Admin Menu | http | `app.contabilizei.com.br/core/admin/view/menu` | 100.00% |
| App - CRM Web - Health | http | `app.contabilizei.com.br/crm/rest/public/health` | 100.00% |
| App - Escrituração Verificação em Tempo Real | http | `app.contabilizei.com.br/escrituracao/cron/VerificarEscrituracaoRealTime` | 100.00% |
| App - Fintech Web - Adyen origin keys | http | `app.contabilizei.com.br/fintech/rest/payment-link/public/adyen/originKeys` | 100.00% |
| App - Fintech Web - Health | http | `app.contabilizei.com.br/fintech/rest/public/health` | 100.00% |
| App - Mobile BFF - Health | http | `app.contabilizei.com.br/mobile/api/public/health` | 100.00% |
| App - Mobile BFF - Versão App | http | `app.contabilizei.com.br/mobile/api/public/versao/validar` | 100.00% |
| App - Mobile Worker - Health | http | `app.contabilizei.com.br/mobile-worker/public/health` | 100.00% |
| App - Monolito - Lista de municípios públicos | http | `app.contabilizei.com.br/rest/public/municipio/listall` | 100.00% |
| App - Pesquisa Usuário - Health | http | `app.contabilizei.com.br/pesquisa/rest/health/check` | 100.00% |
| App - Plataforma App Shell | http | `app.contabilizei.com.br/plataforma/rest/appshell/get` | 100.00% |
| App - Plataforma Menu Principal | http | `app.contabilizei.com.br/plataforma/rest/menu/get` | 100.00% |
| APP Ctbz | http | `app.contabilizei.com.br/` | 100.00% |
| APP Ctbz - Auth - Login Google | http | `app.contabilizei.com.br/loginGoogle` | 99.93% |
| APP Ctbz - Login | keyword | `app.contabilizei.com.br/login` | 99.87% |
| APP Ctbz - Login - Redirect Home SPA | http | `app.contabilizei.com.br/login` | 99.93% |
| APP Ctbz - Login - Redirect Painel | http | `app.contabilizei.com.br/login` | 99.89% |
| APP Ctbz - Pagamentos Admin | http | `app.contabilizei.com/pagamentos-admin/` | 100.00% |
| APP Ctbz - Selecionar Empresa | http | `app.contabilizei.com.br/selecionarempresa` | 100.00% |
| Plataforma App Healthcheck | http | `app.contabilizei.com.br/sistema` | 100.00% |
| Plataforma App Healthcheck - Sem Cache | http | `app.contabilizei.com.br/sistema` | 100.00% |
| SSO API - Verifica Login | http | `sso.contabilizei.com/rest/usuario/islogado` | 100.00% |
| SSO Login | http | `sso.contabilizei.com/login` | 100.00% |
| SSO Solicitação Login Admin | http | `sso.contabilizei.com/public/requestloginadmin` | 99.99% |

### Aquisição (47)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Aquisicao - 1/4 - Dados Pessoais - Checkout | http | `contratar.contabilizei.com.br/` | 100.00% |
| Aquisicao - 2/4 - Dados da empresa - Checkout | http | `contratar.contabilizei.com.br/` | 100.00% |
| Aquisicao - 3/4 - Planos - Checkout | http | `contratar.contabilizei.com.br/` | 100.00% |
| Aquisicao - 4/4 - Pagamento - Checkout | http | `contratar.contabilizei.com.br/` | 100.00% |
| Aquisicao - Abrir Empresa Contabilizei - Com CACHE | http | `www.contabilizei.com.br/abrir-empresa` | 99.94% |
| Aquisicao - Abrir Empresa Contabilizei - Sem CACHE | http | `www.contabilizei.com.br/abrir-empresa` | 99.91% |
| Aquisição - Abrir Empresa SP | keyword | `www.contabilizei.com.br/abrir-empresa/sao-paulo/` | 99.94% |
| Aquisição - API Leads Back Simulador Impostos | json-query | `api-gateway.ctbz.prd/leads-prod/actuator/health` | 100.00% |
| Aquisição - Atividades Empresa Checkout | http | `api-gateway.ctbz.prd/leads-prod/public/atividades-empresa/checkout` | 100.00% |
| Aquisicao - Blog | http | `www.contabilizei.com.br/contabilidade-online/` | 99.94% |
| Aquisicao - Blog - Reforma Tributária | http | `www.contabilizei.com.br/reforma-tributaria/` | 99.91% |
| Aquisicao - Blog Noticias | http | `www.contabilizei.com.br/contabilidade-online/api/ctbz-online/noticias` | 99.94% |
| Aquisicao - Blog Noticias destacadas | http | `www.contabilizei.com.br/contabilidade-online/api/ctbz-online/noticias-destacadas` | 99.94% |
| Aquisicao - Consulta CNAE | http | `contabilizei-site-ssr-iaqkqfl64q-ue.a.run.app/consulta-cnae` | 100.00% |
| Aquisição - Consulta CNAE | keyword | `www.contabilizei.com.br/consulta-cnae/` | 99.94% |
| Aquisição - Consulta CNPJ Cartão | keyword | `www.contabilizei.com.br/consulta-cnpj-cartao/` | 99.94% |
| Aquisicao - Contabilizei Responde | http | `www.contabilizei.com.br/contabilizei-responde/` | 99.94% |
| Aquisicao - contabilizei-leads-back | json-query | `api-gateway.ctbz.prd/leads-prod/actuator/health` | 100.00% |
| Aquisicao - contabilizei-precadastro | json-query | `api-gateway.ctbz.prd/precadastro/rest/public/health` | 100.00% |
| Aquisicao - Fatura Contabilizei - Checkout | http | `app.contabilizei.com.br/checkout/` | 100.00% |
| Aquisicao - Home Contabilizei - Com CACHE | http | `www.contabilizei.com.br/` | 99.93% |
| Aquisicao - Home Contabilizei - Sem CACHE | http | `www.contabilizei.com.br/` | 99.94% |
| Aquisição - HubSpot Send Form | json-query | `api.contabilizei.com.br/aqs/forms/hubspot/send` | 100.00% |
| Aquisicao - HubSpot Status | json-query | `status.hubspot.com/api/v2/status.json` | 87.97% |
| Aquisicao - HubSpot Status Chat Automation | json-query | `status.hubspot.com/api/v2/components.json` | 100.00% |
| Aquisicao - HubSpot Status CRM | json-query | `status.hubspot.com/api/v2/components.json` | 99.83% |
| Aquisicao - HubSpot Status HubSpot APIs | json-query | `status.hubspot.com/api/v2/components.json` | 99.99% |
| Aquisicao - HubSpot Status Integrations | json-query | `status.hubspot.com/api/v2/components.json` | 100.00% |
| Aquisicao - HubSpot Status Marketing Tools | json-query | `status.hubspot.com/api/v2/components.json` | 87.97% |
| Aquisicao - HubSpot Status Mobile | json-query | `status.hubspot.com/api/v2/components.json` | 99.97% |
| Aquisicao - HubSpot Status Reports | json-query | `status.hubspot.com/api/v2/components.json` | 100.00% |
| Aquisicao - HubSpot Status Sales Tools | json-query | `status.hubspot.com/api/v2/components.json` | 87.97% |
| Aquisicao - HubSpot Status Service Tools | json-query | `status.hubspot.com/api/v2/components.json` | 100.00% |
| Aquisicao - HubSpot Status Website | json-query | `status.hubspot.com/api/v2/components.json` | 87.96% |
| Aquisicao - Hubspot Track Event | json-query | `api.contabilizei.com.br/aqs/leads/hubspot/track-event` | 100.00% |
| Aquisição - Leads HubSpot Send | json-query | `api.contabilizei.com.br/aqs/leads/hubspot/send` | 100.00% |
| Aquisição - Microservico Consulta Simples | json-query | `api-gateway.ctbz.prd/microservico-consulta-simples/consulta/actuator/health` | 100.00% |
| Aquisicao - microservico-cep | http | `api-gateway.ctbz.prd/microservico-cep/cep/actuator/health` | 99.97% |
| Aquisicao - Monitoramento Blog Sitemap | http | `www.contabilizei.com.br/blogsitemap-contabilidade-online.xml` | 99.94% |
| Aquisicao - Monitoramento Contabilizei Responde Sitemap | http | `www.contabilizei.com.br/contabilizei-responde.xml` | 99.94% |
| Aquisicao - Monitoramento Hub RT Sitemap | http | `www.contabilizei.com.br/blogsitemap-reforma-tributaria.xml` | 99.93% |
| Aquisicao - Monitoramento Robots.txt Google | http | `www.contabilizei.com.br/robots.txt` | 99.94% |
| Aquisicao - Monitoramento Sitemap CNAE | http | `www.contabilizei.com.br/consulta-cnae.xml` | 99.93% |
| Aquisicao - Monitoramento Sitemap Contabilizei | http | `www.contabilizei.com.br/contabilizei.xml` | 99.93% |
| Aquisicao - Monitoramento Sitemap Geral | http | `www.contabilizei.com.br/contabimap.xml` | 99.94% |
| Aquisicao - qualificacao | keyword | `api-gateway.ctbz.prd/qualificacao/api/uptime-check` | 100.00% |
| Aquisicao - Saai | http | `saai.ctbz.com.br/health` | 94.12% |

### Ativação (3)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Ativação - Onboarding Consulta IPTU | json-query | `api-gateway.ctbz.prd/iptu/q/health` | 99.90% |
| Ativação - Onboarding KYC Orquestrador | json-query | `api-gateway.ctbz.prd/kyc/q/health` | 99.85% |
| Ativação - Onboarding Pendencias Automatica | json-query | `api-gateway.ctbz.prd/pendencias/q/health` | 100.00% |

### Contábil (6)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Contábil - contabil-core | json-query | `api-gateway.ctbz.prd/contabil-core/actuator/health` | 99.95% |
| Contábil - contabil-fechamento-agendador | json-query | `api-gateway.ctbz.prd/contabil-fechamento-agendador/actuator/health` | 100.00% |
| Contábil - contabil-pendencia-documental-web | json-query | `api-gateway.ctbz.prd/contabil-pendencia-documental/actuator/health` | 99.85% |
| Contábil - contabil-relatorios | json-query | `api-gateway.ctbz.prd/contabil-relatorios/actuator/health` | 99.95% |
| Contábil - contabilizei-aplicacao-financeira | json-query | `api-gateway.ctbz.prd/contabilizei-aplicacao-financeira/actuator/health` | 100.00% |
| Contábil - contabilizei-movimentacao-back | json-query | `api-gateway.ctbz.prd/movimentacao/rest/q/health` | 100.00% |

### DevOps, rede e ferramentas (44)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Admin CTBZ | http | `admin.ctbz.com.br/health` | 100.00% |
| Admin CTBZ - Sem Cache | http | `admin.ctbz.com.br/health` | 100.00% |
| API Azion | http | `api.azionapi.net/variables` | 100.00% |
| API Ipify - libera-meu-ip IPv4 | json-query | `api.ipify.org/` | 99.99% |
| API Ipify - libera-meu-ip IPv6 | json-query | `api64.ipify.org/` | 99.93% |
| DevOps - API V4 Azion | json-query | `api.azion.com/v4/workspace/network_lists/37676` | 99.90% |
| DevOps - Azion - APIs | json-query | `status.azion.com/api/v2/components.json` | 99.79% |
| DevOps - Azion - Azion Console | json-query | `status.azion.com/api/v2/components.json` | 99.80% |
| DevOps - Azion - Edge Application | json-query | `status.azion.com/api/v2/components.json` | 99.97% |
| DevOps - Azion - Edge DNS | json-query | `status.azion.com/api/v2/components.json` | 99.99% |
| DevOps - Azion - Edge Firewall | json-query | `status.azion.com/api/v2/components.json` | 99.97% |
| DevOps - Azion API Token Health | keyword | `api.azionapi.net/events/graphql` | 100.00% |
| DevOps - Bitbucket - API | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 99.97% |
| DevOps - Bitbucket - Authentication and user management | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 99.07% |
| DevOps - Bitbucket - Git via HTTPS | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 99.99% |
| DevOps - Bitbucket - Git via SSH | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 100.00% |
| DevOps - Bitbucket - Pipelines | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 98.85% |
| DevOps - Bitbucket - Signup | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 99.97% |
| DevOps - Bitbucket - Web Site | json-query | `bitbucket.status.atlassian.com/api/v2/components.json` | 99.99% |
| DevOps - Contabilizei Mais - HTTPS público (Azion) | http | `www.contabilizeimais.com.br/` | 100.00% |
| DevOps - Docker Hub | http | `hub.docker.com/v2/users/login/` | 100.00% |
| DevOps - GCP Status | keyword | `status.cloud.google.com/incidents.json` | 100.00% |
| DevOps - Grafana | json-query | `grafana.grafana.svc.cluster.local/api/health` | 99.99% |
| DevOps - Guardião | keyword | `admin.ctbz.com.br/ready` | 100.00% |
| DevOps - Guardião - app2 | keyword | `app2-prd-my3tb2lc5q-uc.a.run.app/ready` | 100.00% |
| DevOps - Keycloak API | http | `entrar.ctbz.com.br/realms/ctbz/protocol/openid-connect/token` | 100.00% |
| DevOps - libera-meu-ip | http | `libera-meu-ip.ctbz.com.br/` | 100.00% |
| DevOps - NocoDB banking | http | `nocodb-banking.ctbz.com.br/` | 100.00% |
| DevOps - Uptime Kuma | http | `localhost:3001/dashboard` | 100.00% |
| DNS - Azion NS1 - app.contabilizei.com.br | dns | `app.contabilizei.com.br` | 100.00% |
| DNS - Azion NS2 - app.contabilizei.com.br | dns | `app.contabilizei.com.br` | 99.97% |
| DNS - Azion NS3 - app.contabilizei.com.br | dns | `app.contabilizei.com.br` | 100.00% |
| DNS - Cloudflare 1.1.1.1 - app.contabilizei.com.br | dns | `app.contabilizei.com.br` | 100.00% |
| DNS - Google 8.8.8.8 - api-gateway.contabilizei.com | dns | `api-gateway.contabilizei.com` | 100.00% |
| DNS - Google 8.8.8.8 - app.contabilizei.com.br | dns | `app.contabilizei.com.br` | 100.00% |
| ItOps - Endpoint Central | http | `endpoint-central-admin.contabilizei.com.br/` | 100.00% |
| ItOps - Passbolt | keyword | `pw.contabilizei.com.br/healthcheck/status` | 100.00% |
| Keycloak | http | `admin.ctbz.com.br/health/live` | 100.00% |
| Keycloak - realms | json-query | `entrar.ctbz.com.br/realms/ctbz/.well-known/openid-configuration` | 100.00% |
| Kong Produção | json-query | `api-gateway.ctbz.prd/status/ready` | 99.99% |
| Metabase | json-query | `10.0.4.134/api/health` | 100.00% |
| NocoDB | json-query | `nocodb.ctbz.prd:8080/api/v1/health` | 100.00% |
| Outline | keyword | `outline.ctbz.prd:3000/_health` | 100.00% |
| Zabbix | http | `zabbix-prd.ctbz.com.br/` | 100.00% |

### Engajamento (1)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Engajamento - Mandrill | keyword | `mandrillapp.com/api/1.0/users/ping` | 99.96% |

### Fintech (19)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Fintech - BF (Bank Factory) - Status API | keyword | `api.contabilizei.rubcube.com/v2/application/versions` | 99.97% |
| Fintech - Cerc | json-query | `api-gateway.ctbz.prd/cerc/actuator/health` | 100.00% |
| Fintech - Collections | json-query | `api-gateway.ctbz.prd/collections/actuator/health` | 100.00% |
| Fintech - Conciliação | json-query | `api-gateway.ctbz.prd/fintech-conciliacao/actuator/health` | 100.00% |
| Fintech - CRM | json-query | `api-gateway.ctbz.prd/fintech-crm/actuator/health` | 100.00% |
| Fintech - Dock Webhooks Hub | json-query | `api-gateway.ctbz.prd/fintech-dock-webhooks-hub/actuator/health` | 100.00% |
| Fintech - Extrato | json-query | `api-gateway.ctbz.prd/fintech-extrato/actuator/health` | 100.00% |
| Fintech - fintech-web | json-query | `api-gateway.ctbz.prd/fintech-web/fintech/rest/public/health` | 100.00% |
| Fintech - Integração Bank | json-query | `api-gateway.ctbz.prd/integracao-bank-contabilizei/actuator/health` | 100.00% |
| Fintech - Integração BS2 | json-query | `api-gateway.ctbz.prd/bs2/actuator/health` | 100.00% |
| Fintech - Integração Câmbio Contabilizei | json-query | `api-gateway.ctbz.prd/integracao-cambio-contabilizei/actuator/health` | 100.00% |
| Fintech - Iugu | json-query | `api.iugu.com/status` | 100.00% |
| Fintech - Iugu - Boletos | json-query | `status.iugu.com/api/v2/components.json` | 99.91% |
| Fintech - KYC Orchestrator | json-query | `api-gateway.ctbz.prd/kyc-orchestrator/actuator/health` | 100.00% |
| Fintech - Pagamento Automático | json-query | `api-gateway.ctbz.prd/pagamento-automatico/actuator/health` | 100.00% |
| Fintech - Payments | json-query | `api-gateway.ctbz.prd/payments/actuator/health` | 100.00% |
| Fintech - Recebíveis | json-query | `api-gateway.ctbz.prd/fintech-recebiveis/actuator/health` | 100.00% |
| Fintech - Transfeera | http | `api.transfeera.com/status` | 99.97% |
| Fintech - Unico Status | json-query | `status.unico.io/api/v2/status.json` | 99.12% |

### Fiscal (19)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| eCAC - Gov | keyword | `www.servicos.gov.br/api/v1/status` | 99.42% |
| Fiscal - Agendamento SVC | http | `www.nfe.fazenda.gov.br/AgendamentoSVC/` | 99.40% |
| Fiscal - Autenticação NF-e | http | `www.nfe.fazenda.gov.br/arearestrita/inicial/autenticacao.aspx` | 99.40% |
| Fiscal - Consulta NFE | json-query | `api-gateway.ctbz.prd/microservico-consulta-nfe/status/ping` | 100.00% |
| Fiscal - Controle Acesso FIscal | json-query | `api-gateway.ctbz.prd/controle-acesso-fiscal/actuator/health` | 100.00% |
| Fiscal - Emissor NFSE | keyword | `api-gateway.ctbz.prd/emissor-nfse/api/v1/health/nfse/status` | 100.00% |
| Fiscal - Importação Automatica NFSe | json-query | `api-gateway.ctbz.prd/microservice-importacao-nfse/api/actuator/health` | 100.00% |
| Fiscal - Jettax | http | `morfeu-ctbz.jettax360.com.br/api/nfse/cities` | 99.99% |
| Fiscal - microserviço-emissao-nfe | json-query | `api-gateway.ctbz.prd/emissor-nfe/status/ping` | 100.00% |
| Fiscal - Notas Tomadas | http | `api-gateway.ctbz.prd/notas-tomadas/api/v1/health/status` | 100.00% |
| Fiscal - Prefeitura de Belo Horizonte | http | `cas.pbh.gov.br/cas/css/cas.css` | 99.97% |
| Fiscal - Prefeitura de Curitiba | http | `isscuritiba.curitiba.pr.gov.br/iss/` | 99.97% |
| Fiscal - Prefeitura de Porto Alegre | keyword | `nfe.portoalegre.rs.gov.br/cas/login` | 100.00% |
| Fiscal - Prefeitura de Recife | http | `nfse.recife.pe.gov.br/senhaweb/login.aspx` | 99.72% |
| Fiscal - Prefeitura de SP | http | `nfe.prefeitura.sp.gov.br/` | 98.43% |
| Fiscal - Prefeitura RJ | http | `notacarioca.rio.gov.br/senhaweb/login.aspx` | 97.98% |
| Fiscal - Tecnospeed | http | `api.plugnotas.com.br/nfse/cidades` | 99.97% |
| Fiscal - Visualização NFSe Contabilizei | http | `app.contabilizei.com.br/nfse/` | 100.00% |
| Fiscal - Visualização NFSe São Paulo | http | `nfe.prefeitura.sp.gov.br/contribuinte/notaprint.aspx` | 98.38% |

### Onboarding e Retenção (9)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Onboarding e Retenção - Classificador Fiscal CNAE | json-query | `classificador-fiscal-cnae-prd-y4pmohaw7q-uc.a.run.app/health` | 100.00% |
| Onboarding e Retenção - contabilizei-abertura | json-query | `api-gateway.ctbz.prd/abertura/rest/public/health` | 100.00% |
| Onboarding e Retenção - contabilizei-abertura-cnae | json-query | `contabilizei-abertura-cnae-prd-1077398587160.us-central1.run.app/api/contabilizei-abertura` | 100.00% |
| Onboarding e Retenção - contabilizei-certificados | json-query | `api-gateway.ctbz.prd/certificados/certificado/api/v1/health` | 100.00% |
| Onboarding e Retenção - Multiusuarios | http | `api-gateway.ctbz.prd/sec-mfa-multi-usuarios/health` | 100.00% |
| Onboarding e Retenção - onboarding-kyc-orquestrador | json-query | `api-gateway.ctbz.prd/kyc/q/health` | 100.00% |
| Onboarding e Retenção - plataforma-cadastro-prd | json-query | `plataforma-cadastro-prd-349586315360.us-central1.run.app/api/plataforma-cadastro/actuator/` | 100.00% |
| Onboarding e Retenção - SSO Health Probe | http | `sso.contabilizei.com/health` | 100.00% |
| Onboarding e Retenção - totp-api | http | `api-gateway.ctbz.prd/sec-mfa-api/health` | 100.00% |

### Processos e Automação (1)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Processos e Automação - Appfire JMWE | json-query | `status.appfire.com/api/v2/components.json` | 99.97% |

### QA (4)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| QA - CNPJ Demo (cnpj.ws) | json-query | `publica.cnpj.ws/cnpj/YK644N0B000110` | 99.93% |
| QA - CNPJ Demo (cnpja.com) | json-query | `api.cnpja.com/v2/establishments/YK644N0B000110` | 99.93% |
| QA - CNPJ Demo (opencnpj.org) | json-query | `api.opencnpj.org/YK644N0B000110` | 100.00% |
| QA - CNPJ Demo (receitaws.com.br) | json-query | `receitaws.com.br/v1/cnpj/YK644N0B000110` | 100.00% |

### Reforma Tributária (2)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Reforma Tributária - Códigos Tributários (Interno) | json-query | `api-gateway.ctbz.prd/codigos-tributarios/actuator/health` | 99.99% |
| Reforma Tributária - Motor Calculo IBS CBS (Interno) | json-query | `api-gateway.ctbz.prd/motor-calculo-ibs-cbs/actuator/health` | 99.99% |

### Status de fornecedores (27)

| Monitor | Tipo | Alvo | Disponib. 30d |
| --- | --- | --- | --- |
| Bitbucket Status API | json-query | `bitbucket.status.atlassian.com/api/v2/status.json` | 98.72% |
| CloudFlare CDN Cache Purge | json-query | `www.cloudflarestatus.com/api/v2/components.json` | 100.00% |
| CloudFlare CDN/Cache | json-query | `www.cloudflarestatus.com/api/v2/components.json` | 98.86% |
| GitLab - API | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 99.89% |
| GitLab - Background Processing | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - Canary | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - CI/CD | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - CI/CD - Hosted runners on Linux | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - CI/CD - Hosted runners on macOS | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - CI/CD - Self-managed runners | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - Container Registry | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - docs.gitlab.com | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - GitLab agent server for Kubernetes | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - GitLab Duo | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 99.99% |
| GitLab - Package Registry | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 100.00% |
| GitLab - SAML SSO - GitLab SaaS | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 99.97% |
| GitLab - Website | json-query | `status.gitlab.com/1.0/status/5b36dc6502d06804c08349f7` | 99.90% |
| Jira Cloud - Administration | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 100.00% |
| Jira Cloud - API ServerInfo | http | `contabilizeicontabilidade.atlassian.net/rest/api/3/serverInfo` | 100.00% |
| Jira Cloud - Authentication and User Management | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 99.09% |
| Jira Cloud - Automation for Jira | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 99.91% |
| Jira Cloud - Create and edit | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 99.49% |
| Jira Cloud - Notifications | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 100.00% |
| Jira Cloud - Search | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 99.83% |
| Jira Cloud - Signup | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 100.00% |
| Jira Cloud - Viewing content | json-query | `jira-software.status.atlassian.com/api/v2/components.json` | 99.62% |
| Jira Status API | json-query | `jira-software.status.atlassian.com/api/v2/status.json` | 98.43% |

## Grupos

AIDA, Aquisição, Ativação, Billing, Canais, Contábil, DevOps, Engajamento, Engenharia Canais, Experts, Fintech, Fiscal, ItOps, Mobile, Onboarding e Retenção, Plataforma, Processos e Automação, QA, Reforma Tributária, Teste Kong, Testes Endpoints, Visão Cliente.
