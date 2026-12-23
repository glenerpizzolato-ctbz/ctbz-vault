---
name: inventario-sistemas-engenharia-canais
description: "Inventário dos 58 sistemas do time Engenharia Canais: tipo, onde roda (Cloud Run, GKE, functions, Storage, Zendesk), projeto e namespace, situação, exposição à internet com o card que trata cada uma, repositório e contatos do time"
metadata:
  type: reference
tags:
  - infra
  - inventario
  - seguranca
  - engenharia-canais
fonte: "https://docs.google.com/spreadsheets/d/1cufRXqXcOQzWVvcq8vAue6FijGPng2rndW_kkkFtJJQ/edit"
retrato: 2026-12-22
lido_em: 2026-12-23
---

# Inventário de sistemas: Engenharia Canais

Quais sistemas são do time, onde cada um roda e quem alcança cada um pela internet. Cópia da planilha [Inventário Sistemas - Engenharia Canais](https://docs.google.com/spreadsheets/d/1cufRXqXcOQzWVvcq8vAue6FijGPng2rndW_kkkFtJJQ/edit), feita por um colega do time a partir do GitLab (`ctbz/experts` e `ctbz/atendimento`) em 22/12/2026. A planilha é a fonte: se divergir, vale ela (e esta nota precisa ser atualizada).

São **58 sistemas**: 23 no Cloud Run, 13 Cloud Functions, 12 no GKE, 6 no Cloud Storage, 3 apps do Zendesk e 1 biblioteca. **18 estão abertos sem autenticação**: 5 no Cloud Run e as 13 functions `zendeskbot-*`.

## Cloud Run

O nome do serviço no GCP nem sempre é o do repositório: `experts-tarefas-assessor` roda como `experts-zendesk`, `team-knowledge-base` como `team-kb` e `atalhos` como `atalhos-engenharia`.

| Sistema | Tipo | Projeto GCP | Serviço no Cloud Run | Situação | Exposição | Card | Repositório |
| --- | --- | --- | --- | --- | --- | --- | --- |
| experts-tarefas-assessor | Serviço | `contabilizei-experts-prd` | [experts-zendesk](https://console.cloud.google.com/run/detail/us-central1/experts-zendesk/metrics?project=contabilizei-experts-prd) | Ativo | Aberto, sem autenticação | [PRD-184312](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184312) | [experts-tarefas-assessor](https://gitlab.com/ctbz/experts/backend/experts-tarefas-assessor) |
| team-knowledge-base | Ferramenta interna | `atendimento-canais-dev` | [team-kb](https://console.cloud.google.com/run/detail/southamerica-east1/team-kb/metrics?project=atendimento-canais-dev) | Ativo | Aberto, sem autenticação | [PRD-184317](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184317) | [team-knowledge-base](https://gitlab.com/ctbz/experts/ferramentas/team-knowledge-base) |
| ultimateai-webhook | Serviço | `atendimento-canais-prd` | [ultimateai-webhook](https://console.cloud.google.com/run/detail/us-central1/ultimateai-webhook/metrics?project=atendimento-canais-prd) | Ativo | Aberto, sem autenticação | [PRD-184313](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184313) | [ultimateai-webhook](https://gitlab.com/ctbz/experts/atendimento-canais/ultimateai-webhook) |
| webhook-gitlab | Ferramenta interna | `atendimento-canais-prd` | [webhook-gitlab](https://console.cloud.google.com/run/detail/us-central1/webhook-gitlab/metrics?project=atendimento-canais-prd) | Ativo | Aberto, sem autenticação | [PRD-184315](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184315) | [webhook-gitlab](https://gitlab.com/ctbz/experts/atendimento-canais/webhook-gitlab) |
| zendesk-proxy | Serviço | `atendimento-canais-prd` | [zendesk-proxy-prd](https://console.cloud.google.com/run/detail/us-central1/zendesk-proxy-prd/metrics?project=atendimento-canais-prd) | Ativo | Aberto, sem autenticação | [PRD-184316](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184316) | [zendesk-proxy](https://gitlab.com/ctbz/experts/atendimento-canais/zendesk-proxy) |
| agent-eval | Serviço | `atendimento-canais-prd` | [agent-eval-prd](https://console.cloud.google.com/run/detail/us-central1/agent-eval-prd/metrics?project=atendimento-canais-prd) | Ativo | Aberto, com IAM | [PRD-184322](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184322) | [agent-eval](https://gitlab.com/ctbz/experts/atendimento-canais/agent-eval) |
| emissor-whatsapp-reports | Serviço | `contabilizei-experts-prd` | [emissor-whatsapp-reports](https://console.cloud.google.com/run/detail/us-central1/emissor-whatsapp-reports/metrics?project=contabilizei-experts-prd) | Em substituição | Aberto, com IAM | [PRD-184320](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184320) | [emissor-whatsapp-reports](https://gitlab.com/ctbz/experts/backend/emissor-whatsapp-reports) |
| experts-alertas | Serviço | `contabilizei-experts-prd` | [experts-alertas](https://console.cloud.google.com/run/detail/us-central1/experts-alertas/metrics?project=contabilizei-experts-prd) | Não evoluir | Aberto, com IAM | [PRD-184323](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184323) | [experts-alertas](https://gitlab.com/ctbz/experts/backend/experts-alertas) |
| experts-async-publisher | Serviço | `contabilizei-experts-prd` | [experts-async-publisher](https://console.cloud.google.com/run/detail/us-central1/experts-async-publisher/metrics?project=contabilizei-experts-prd) | Ativo | Aberto, com IAM | [PRD-184319](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184319) | [experts-async-publisher](https://gitlab.com/ctbz/experts/backend/experts-async-publisher) |
| experts-nfs | Serviço | `contabilizei-experts-prd` | [experts-nfs](https://console.cloud.google.com/run/detail/us-central1/experts-nfs/metrics?project=contabilizei-experts-prd) | Ativo | Aberto, com IAM | [PRD-184318](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184318) | [experts-nfs](https://gitlab.com/ctbz/experts/backend/experts-nfs) |
| function-html-to-pdf | Function | `contabilizei-experts-prd` | [function-html-to-pdf](https://console.cloud.google.com/run/detail/us-central1/function-html-to-pdf/metrics?project=contabilizei-experts-prd) | Ativo | Aberto, com IAM | [[PRD-183550]] | [experts-functions](https://gitlab.com/ctbz/experts/backend/experts-functions) |
| function-pendencias-oportunidades | Function | `contabilizei-experts-prd` | [function-pendencias-oportunidades](https://console.cloud.google.com/run/detail/us-central1/function-pendencias-oportunidades/metrics?project=contabilizei-experts-prd) | Ativo | Aberto, com IAM | [[PRD-183550]] | [experts-functions](https://gitlab.com/ctbz/experts/backend/experts-functions) |
| html-to-pdf | Serviço | `contabilizei-experts-prd` | [html-to-pdf](https://console.cloud.google.com/run/detail/us-central1/html-to-pdf/metrics?project=contabilizei-experts-prd) | Em substituição | Aberto, com IAM | [PRD-184324](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184324) | [html-to-pdf](https://gitlab.com/ctbz/experts/backend/html-to-pdf) |
| atalhos | Ferramenta interna | `atendimento-canais-dev` | [atalhos-engenharia](https://console.cloud.google.com/run/detail/us-central1/atalhos-engenharia/metrics?project=atendimento-canais-dev) | Ativo | Aberto, com IAP | [PRD-184325](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184325) | [atalhos](https://gitlab.com/ctbz/experts/ferramentas/atalhos) |
| experts-api-gateway | Infraestrutura | `contabilizei-experts-prd` | [experts-api-gateway](https://console.cloud.google.com/run/detail/us-central1/experts-api-gateway/metrics?project=contabilizei-experts-prd) | Ativo | Fechado (load balancer) | — | [experts-api-gateway](https://gitlab.com/ctbz/experts/backend/experts-api-gateway) |
| alert-monitor | Ferramenta interna | `atendimento-canais-prd` | [alert-monitor-prd](https://console.cloud.google.com/run/detail/us-central1/alert-monitor-prd/metrics?project=atendimento-canais-prd) | Ativo | Fechado (interno) | — | [alert-monitor](https://gitlab.com/ctbz/experts/atendimento-canais/alert-monitor) |
| atendimento-canais-admin | Frontend | `atendimento-canais-prd` | [atendimento-canais-admin-prd](https://console.cloud.google.com/run/detail/us-central1/atendimento-canais-admin-prd/metrics?project=atendimento-canais-prd) | Ativo | Fechado (interno) | — | [atendimento-canais-admin](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin) |
| canais-adk | Serviço | `atendimento-canais-prd` | [canais-adk-prd](https://console.cloud.google.com/run/detail/us-central1/canais-adk-prd/metrics?project=atendimento-canais-prd) | Ativo | Fechado (interno) | — | [canais-adk](https://gitlab.com/ctbz/experts/atendimento-canais/canais-adk) |
| canais-certificado-digital | Serviço | `atendimento-canais-prd` | [canais-certificado-digital-prd](https://console.cloud.google.com/run/detail/us-central1/canais-certificado-digital-prd/metrics?project=atendimento-canais-prd) | Ativo | Fechado (interno) | — | [canais-certificado-digital](https://gitlab.com/ctbz/experts/atendimento-canais/canais-certificado-digital) |
| function-email-holerites | Function | `contabilizei-experts-prd` | [function-email-holerites](https://console.cloud.google.com/run/detail/us-central1/function-email-holerites/metrics?project=contabilizei-experts-prd) | Ativo | Fechado (interno) | — | [experts-functions](https://gitlab.com/ctbz/experts/backend/experts-functions) |
| function-email-sender | Function | `contabilizei-experts-prd` | [function-email-sender](https://console.cloud.google.com/run/detail/us-central1/function-email-sender/metrics?project=contabilizei-experts-prd) | Ativo | Fechado (interno) | — | [experts-functions](https://gitlab.com/ctbz/experts/backend/experts-functions) |
| function-experts-clientes-emails | Function | `contabilizei-experts-prd` | [function-experts-clientes-emails](https://console.cloud.google.com/run/detail/us-central1/function-experts-clientes-emails/metrics?project=contabilizei-experts-prd) | Ativo | Fechado (interno) | — | [experts-functions](https://gitlab.com/ctbz/experts/backend/experts-functions) |
| meta-webhooks | Serviço | `ctbz-meta-prd` | [meta-webhooks](https://console.cloud.google.com/run/detail/us-central1/meta-webhooks/metrics?project=ctbz-meta-prd) | Ativo | Fechado (interno) | — | [meta-webhooks](https://gitlab.com/ctbz/experts/atendimento-canais/meta-webhooks) |

## Cloud Functions (`zendeskbot-*`)

As 13 ficam no projeto `contabilizei-crm`, no repositório [zendeskbot-functions](https://gitlab.com/ctbz/atendimento/geral/zendeskbot-functions). Todas ativas, **abertas sem autenticação** e tratadas no [PRD-184314](https://contabilizeicontabilidade.atlassian.net/browse/PRD-184314).

- [zendeskbot-check-numerical-answer](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-check-numerical-answer/metrics?project=contabilizei-crm)
- [zendeskbot-compare-values](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-compare-values/metrics?project=contabilizei-crm)
- [zendeskbot-conditional](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-conditional/metrics?project=contabilizei-crm)
- [zendeskbot-config](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-config/metrics?project=contabilizei-crm)
- [zendeskbot-delay](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-delay/metrics?project=contabilizei-crm)
- [zendeskbot-loop](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-loop/metrics?project=contabilizei-crm)
- [zendeskbot-multiply-two-string-values](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-multiply-two-string-values/metrics?project=contabilizei-crm)
- [zendeskbot-parse-string-to-number](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-parse-string-to-number/metrics?project=contabilizei-crm)
- [zendeskbot-request-delay](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-request-delay/metrics?project=contabilizei-crm)
- [zendeskbot-return-element-at-index](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-return-element-at-index/metrics?project=contabilizei-crm)
- [zendeskbot-return-list-property](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-return-list-property/metrics?project=contabilizei-crm)
- [zendeskbot-validate-date](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-validate-date/metrics?project=contabilizei-crm)
- [zendeskbot-validate-finantial-value](https://console.cloud.google.com/run/detail/us-central1/zendeskbot-validate-finantial-value/metrics?project=contabilizei-crm)

## GKE

| Sistema | Tipo | Projeto GCP | Namespace | Situação | Exposição | Repositório |
| --- | --- | --- | --- | --- | --- | --- |
| [bots-api](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/atendimento-canais-prd/bots-api/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `atendimento-canais-prd` | Ativo | Kong público, com rota sem chave | [bots-api](https://gitlab.com/ctbz/experts/atendimento-canais/bots-api) |
| [experts-service](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/experts-prd/experts-service/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `experts-prd` | Ativo | Kong público, com rota sem chave | [experts-service](https://gitlab.com/ctbz/experts/backend/experts-service) |
| [ms-relatorio-faturamento](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/experts-prd/ms-relatorio-faturamento/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `experts-prd` | Ativo | Kong público, com rota sem chave | [ms-relatorio-faturamento](https://gitlab.com/ctbz/experts/backend/ms-relatorio-faturamento) |
| [relacionamento-service](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/crm-prd/relacionamento-service/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `crm-prd` | Ativo | Kong público, com rota sem chave | [relacionamento-service](https://gitlab.com/ctbz/experts/backend/relacionamento-service) |
| [ticketing-service](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/proc-auto-prd/ticketing-service/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `proc-auto-prd` | Ativo | Kong público, com rota sem chave | [ticketing-service](https://gitlab.com/ctbz/experts/backend/ticketing-service) |
| [contato-service](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/atendimento-canais-prd/contato-service/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `atendimento-canais-prd` | Ativo | Kong público, com chave | [contato-service](https://gitlab.com/ctbz/experts/atendimento-canais/contato-service) |
| [email-service](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/atendimento-canais-prd/email-service/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `atendimento-canais-prd` | Ativo | Kong público, com chave | [email-service](https://gitlab.com/ctbz/experts/atendimento-canais/email-service) |
| [experts-ms-nps](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/experts-prd/experts-ms-nps/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `experts-prd` | Em substituição | Kong público, com chave | [experts-ms-nps](https://gitlab.com/ctbz/experts/backend/experts-ms-nps) |
| [microsservico-agrupamento-guias](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/atendimento-canais-prd/microsservico-agrupamento-guias/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `atendimento-canais-prd` | Ativo | Kong público, com chave | [microsservico-agrupamento-guias](https://gitlab.com/ctbz/experts/atendimento-canais/microsservico-agrupamento-guias) |
| [survey-service](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/atendimento-canais-prd/survey-service/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `atendimento-canais-prd` | Ativo | Kong público, com chave | [survey-service](https://gitlab.com/ctbz/experts/atendimento-canais/survey-service) |
| [zendesk-agents](https://console.cloud.google.com/kubernetes/deployment/us-central1/contabilizei-private-cluster-prod-01/crm-prd/zendesk-agents/overview?project=contabilizei-prod-01) | Serviço | `contabilizei-prod-01` | `crm-prd` | Ativo | Kong interno | [zendesk-agents](https://gitlab.com/ctbz/experts/atendimento-canais/zendesk-agents) |
| [dependabot](https://console.cloud.google.com/kubernetes/deployment/us-central1-a/contabilizei-private-cluster-dev-01/atendimento-canais-dev/dependabot/overview?project=contabilizei-dev-01) | Ferramenta interna | `contabilizei-dev-01` | `atendimento-canais-dev` | Ativo | Não verificado | [dependabot](https://gitlab.com/ctbz/experts/ferramentas/dependabot) |

## Frontends, apps do Zendesk e biblioteca

Todos ativos.

| Sistema | Onde roda | Bucket (`contabilizei-frontends`) | Exposição | Repositório |
| --- | --- | --- | --- | --- |
| experts-admin | Cloud Storage | [ctbz-admin-prd/experts](https://console.cloud.google.com/storage/browser/ctbz-admin-prd/experts?project=contabilizei-frontends) | Não verificado | [experts-admin](https://gitlab.com/ctbz/experts/frontend/experts-admin) |
| relacionamento-admin | Cloud Storage | [ctbz-admin-prd/relacionamento](https://console.cloud.google.com/storage/browser/ctbz-admin-prd/relacionamento?project=contabilizei-frontends) | Não verificado | [relacionamento-admin](https://gitlab.com/ctbz/experts/frontend/relacionamento-admin) |
| relatorio-faturamento-admin | Cloud Storage | [ctbz-admin-prd/relatorio-faturamento](https://console.cloud.google.com/storage/browser/ctbz-admin-prd/relatorio-faturamento?project=contabilizei-frontends) | Não verificado | [relatorio-faturamento-admin](https://gitlab.com/ctbz/experts/frontend/relatorio-faturamento-admin) |
| tarefas-assessor-admin | Cloud Storage | [ctbz-admin-prd/zendesk](https://console.cloud.google.com/storage/browser/ctbz-admin-prd/zendesk?project=contabilizei-frontends) | Não verificado | [tarefas-assessor-admin](https://gitlab.com/ctbz/experts/frontend/tarefas-assessor-admin) |
| webviews-frontend | Cloud Storage | [ctbz-webview-prd/webviews](https://console.cloud.google.com/storage/browser/ctbz-webview-prd/webviews?project=contabilizei-frontends) | Não verificado | [webviews-frontend](https://gitlab.com/ctbz/experts/atendimento-canais/webviews-frontend) |
| contabilizei-crm-widget-window | Cloud Storage | não informado | Não verificado | [contabilizei-crm-widget-window](https://gitlab.com/ctbz/atendimento/geral/contabilizei-crm-widget-window) |
| zendeskapp-background | Zendesk | — | Dentro do Zendesk | [zendeskapp-background](https://gitlab.com/ctbz/atendimento/geral/zendeskapp-background) |
| zendeskapp-concierge | Zendesk | — | Dentro do Zendesk | [zendeskapp-concierge](https://gitlab.com/ctbz/atendimento/geral/zendeskapp-concierge) |
| zendeskapp-whatsapp-ativo | Zendesk | — | Dentro do Zendesk | [zendeskapp-whatsapp-ativo](https://gitlab.com/ctbz/atendimento/geral/zendeskapp-whatsapp-ativo) |
| js-libraries (biblioteca) | — | — | Não se aplica | [js-libraries](https://gitlab.com/ctbz/experts/geral/js-libraries) |

## O que significa cada exposição

| Exposição | Sistemas | Significado |
| --- | --- | --- |
| Aberto, sem autenticação | 18 | Qualquer um na internet chama a URL. Só a própria aplicação pode barrar. |
| Aberto, com IAM | 8 | A URL é pública, mas o Google só deixa passar quem tem credencial com permissão. |
| Aberto, com IAP | 1 | A URL é pública, mas o Google pede o login da empresa antes. |
| Kong público, com rota sem chave | 5 | Ao menos um caminho público não pede chave no Kong. Nele, só a aplicação barra (login ou assinatura). |
| Kong público, com chave | 5 | Acessível pela internet no Kong, e todas as rotas pedem chave. |
| Kong interno | 1 | No Kong, só tem rota no endereço interno, dentro da rede da empresa. |
| Fechado (load balancer) | 1 | A URL direta não atende a internet. De fora, só pelo load balancer. |
| Fechado (interno) | 8 | A URL direta só atende a rede interna. Rota pública no Kong não foi conferida. |
| Dentro do Zendesk | 3 | App que abre dentro do Zendesk. |
| Não verificado | 7 | Ainda não sabemos se é acessível de fora. |
| Não se aplica | 1 | Não fica no ar, como uma biblioteca. |

## Contatos do time

| Nome | Papel | E-mail |
| --- | --- | --- |
| Eugenio Bonadio | Gerente | eugenio.bonadio@contabilizei.com.br |
| Lucas Knabben | Produto | lucas.knabben@contabilizei.com.br |
| Jaqueline Mafra | Produto | jaqueline.mafra@contabilizei.com.br |
| Rafael Maestro | Dev | rafael.maestro@contabilizei.com.br |
| Glener Pizzolato | Dev | glener.pizzolato@contabilizei.com.br |
| Henrique Aurelio | Dev | henrique.aurelio@contabilizei.com.br |
| Luiz Nascimento | Dev | luiz.nascimento@contabilizei.com.br |

## Conferência no GCP (23/12/2026)

Não vem da planilha: comparação com `gcloud run services list`. Nos projetos `contabilizei-experts-prd`, `atendimento-canais-prd`, `atendimento-canais-dev` e `contabilizei-crm`, os serviços listados existem e o ingress bate com a exposição (`all` nos abertos, `internal` nos fechados). O `meta-webhooks` não foi conferido (sem permissão no projeto `ctbz-meta-prd`), nem IAM, IAP e Kong.

Serviços com ingress `all` nesses projetos que **não estão na planilha** (falta confirmar se são do time e se ainda são usados):

- `function-zendesk-organizations-update` (`contabilizei-experts-prd`): já citada no [[PRD-183550]]
- `emissor-whatsapp-massivo` (`contabilizei-experts-prd`)
- `experts-twilio-metrics` (`contabilizei-experts-prd`)
- `team-kb-ui` e `pm-calls-dev` (`atendimento-canais-dev`)

Fora dessa lista ficaram as versões de dev de sistemas que a planilha já cobre em prd (`agent-eval-dev`, `ultimateai-webhook`, `webhook-gitlab` e `zendesk-proxy-dev`, também com ingress `all`).

## Relacionadas

- [[cloud-run-servicos]] e [[gke-workloads]]: catálogo gerado do GCP, com todos os serviços de cada projeto
- [[grafo-chamadas-canais]]: quem chama quem entre os repositórios
- [[_repositories-indice|Repositórios]]: notas de cada repositório
