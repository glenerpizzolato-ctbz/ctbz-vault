---
name: 2026-11-27-rotas-pubsub-abertas-agrupamento
description: "Correção do achado P0 do Farol: rotas /pubsub do microsservico-agrupamento-guias publicavam em qualquer tópico sem autenticação"
metadata:
  type: project
tags:
  - performance
titulo: "Rotas /pubsub abertas no microsservico-agrupamento-guias (Farol P0)"
data: 2026-11-27
periodo: 2026QD3
categorias: [seguranca]
impacto: alto
fontes: ["[[PRD-179714]]", "[[seguranca-farol-bfla-bola]]", "[[rota-pubsub-sem-autenticacao]]", "[[validacao-iam-pubsub-por-recurso]]"]
---

# Rotas /pubsub abertas no microsservico-agrupamento-guias (Farol P0)

## Contexto

O Farol apontou como P0 que o `PubSubApi` do `microsservico-agrupamento-guias` expunha `POST /pubsub/{topico}`, que publica qualquer body em qualquer tópico do Pub/Sub com a Service Account do pod. Isso permitiria injetar mensagens nos tópicos de envio de e-mail e WhatsApp e mandar guias e boletos falsos aos clientes pelos canais oficiais.

## O que fiz

- Validei o achado contra o código e a config do Kong: pela internet sem credencial não alcança (key-auth + ACL), mas alcança por qualquer um dos 5 consumers do grupo (o Kong libera todo o prefixo) e por qualquer pod do cluster, sem credencial. Também identifiquei que o tópico aceita nome completo de outro projeto, limitado só pelo IAM da SA, e corrigi premissas do relatório (host, build Maven).
- Confirmei que as rotas não tinham consumidor (outros repositórios e Bruno), abri o card com sub-tasks e o MR que remove o controller, o teste e as rotas do catálogo.
- Deixei mapeados os próximos passos de defesa em profundidade (IAM da SA restrito aos tópicos usados, autenticação na aplicação).
- Defesa em profundidade (30/11/2026): mapeei no código e no GCP os 7 tópicos e as 9 subscriptions que o serviço usa de fato, por ambiente, e confirmei que a SA do Terraform é outra e fica fora do ajuste. Com isso, o Pub/Sub da SA de runtime passou do projeto inteiro para cada tópico e cada subscription (vault-roleset !764/!765). Validei depois do merge: bindings conferidos 1 a 1 pelo Cloud Asset, troca da SA nos pods, regressão completa em dev (45 de 46 OK; a única falha é conhecida e não tem relação com IAM) e tráfego real em prd (mais de 85 mil acks nas subscriptions ativas, sem erro de permissão).
- Achado BFLA (P2, 09/12/2026): o serviço não tinha autorização de entrada nenhuma. Implementei autorização deny-by-default na própria aplicação (toda rota declara quem pode chamá-la, com teste que trava rota nova sem regra), troquei as 8 rotas de job/lote para POST aceitando só o ID token OIDC do Cloud Scheduler (validado com token real do Google), removi as rotas legadas e o `DELETE /guia` sem consumidor, e ajustei os jobs do Scheduler de dev e prd no mesmo MR (!106).

## Resultado

Superfície de publicação arbitrária no Pub/Sub de prod removida, sem impacto em consumidores (1166 testes passando). Mesmo que a SA vaze, ela agora só alcança os 7 tópicos e as 9 subscriptions do próprio serviço, em vez de todos os projetos `atendimento-canais` e CRM, sem regressão nas notificações.

## Evidências

- [[PRD-179714]] · MR !105 https://gitlab.com/ctbz/experts/atendimento-canais/microsservico-agrupamento-guias/-/merge_requests/105
- Análise: [[rota-pubsub-sem-autenticacao]] · BFLA: [[seguranca-farol-bfla-bola]], MR !106 https://gitlab.com/ctbz/experts/atendimento-canais/microsservico-agrupamento-guias/-/merge_requests/106
- IAM por recurso: vault-roleset !764 (dev) e !765 (prd); validação em [[validacao-iam-pubsub-por-recurso]]
