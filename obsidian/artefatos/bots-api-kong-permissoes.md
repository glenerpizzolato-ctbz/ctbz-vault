---
name: bots-api-kong-permissoes
description: "Artefato Kong do bots-api: permissões por consumidor - matriz dos 10 consumers (apikey) x grupos de rotas, uso real no log do Kong de prd, e proposta de decK com uma rota/grupo ACL por permissão para cada consumidor acessar só o que usa"
metadata:
  type: reference
tags:
  - artefatos
  - bots-api
  - kong
  - seguranca
link: https://claude.ai/artifact/J6BMGqsBC8wjocQnLmv5yZ
arquivo: arquivos/bots-api-kong-permissoes.html
slug_artefato: 8a647446-5c4f-426b-bf93-43d2d1f6e708
criado_em: 2026-12-11
atualizado_em: 2026-12-11
retrato: "kong-config origin/master 4860de6, bots-api master 54fff17, log do Kong de prd (namespace kong, campo consumer) de 25/11 a 11/12/2026"
---

# Kong do bots-api: permissões por consumidor

Link: https://claude.ai/artifact/J6BMGqsBC8wjocQnLmv5yZ · cópia: [arquivos/bots-api-kong-permissoes.html](arquivos/bots-api-kong-permissoes.html)

## O que mostra

- Kong hoje: `bots-api.bff.route` (`/bots-api/bff`, sem plugin, JWT validado no serviço) e `bots-api.route` (`/bots-api`, todos os métodos, `key-auth` + `acl allow: [bots-api]`, grupo que os 10 consumers têm).
- Matriz consumidor × 12 grupos de rotas: só 18 de 120 combinações são usadas; 102 ficam liberadas sem uso.
- Uso real por consumidor (método, rota, volume, janela) a partir do log do Kong de prd.
- Ideal: 8 rotas com grupo ACL próprio (health, ultimate-bot, warmup, horarios-leitura, empresa-leitura, flags-leitura, flags-escrita, csat), sem rota S2S para gravação de horários, CRUD de avisos, `/infra/v1/cache` e rotas sem uso; `bruno-experts` sai de prd. YAML decK pronto para copiar e rollout em 2 fases (rotas novas convivendo com a antiga, depois remover a `bots-api.route`).

## Conclusão principal

A restrição por consumidor cabe toda no Kong (modelo escolhido: máquina no Kong, usuário na `/bff`), sem mudar o bots-api. Achado à parte: o kill switch do alerta barrado-whatsapp foi acionado à mão em 01/12 pela rota `/infra/v1/cache` com a apikey do atendimento-zendesk.

## Como o uso foi levantado

`gcloud logging read` no projeto `contabilizei-prod-01`, `resource.labels.namespace_name="kong"` e `jsonPayload.consumer="<consumer>"` (o log JSON do Kong traz `consumer`, `method`, `uri`, `upstream_uri`, `status`). O log disponível começava em 25/11; Ultimate e Pub/Sub batem o limite de 30 mil entradas em 2–4 dias, então as rotas raras foram buscadas à parte com `NOT jsonPayload.upstream_uri:(...)`. O `bq` não lê o Log Analytics do `_Default` (dataset não vinculado).

## Quando atualizar

Ao criar rota nova no bots-api, ao adicionar consumer no `kong-config`, ou depois de aplicar a mudança no Kong (marcar o que foi feito).

## Relacionadas

- [[PRD-182418]] (card da mudança no Kong) · [[permissao-por-consumer-no-kong]]
- [[_bots-api-indice|bots-api]] · [[seguranca-keycloak-middleware-sem-assinatura]] · [[dependencias-bots-api]]
