---
name: app-engine-sem-vpn-rota-publica
description: "App Engine (*.appspot.com) fechado para a internet: com VPN usa as URLs appspot de sempre; sem VPN, a rota pública do api-gateway (Kong atrás da Azion), com um prefixo por serviço e ambiente (contabilizeiapp dev-01 a dev-06/hom/prd, contabilizei-nfe, guias-web); 403 HTML da Azion x 404 do App Engine"
metadata:
  type: reference
tags:
  - apis
  - app-engine
  - kong
  - azion
  - bruno
criado_em: 2026-12-18
fonte: informativo do time no chat (Bruno/Postman sem VPN)
---

# App Engine (appspot) sem VPN: rota pública do api-gateway

O acesso direto ao App Engine (`*.appspot.com`) foi fechado para a internet.

- **Com VPN**: o App Engine continua acessível pelas URLs appspot de sempre.
- **Sem VPN**: usar a rota pública do api-gateway (Kong, atrás da Azion), listada abaixo.

Na rota pública, o api-gateway recebe a chamada com um prefixo por serviço, tira o prefixo e repassa o resto do caminho ao App Engine. Só muda o início da URL: caminho, parâmetros, headers e token continuam iguais.

| Com VPN | Sem VPN |
| --- | --- |
| `https://importacao-notas-worker-dot-contabilizeiapp-dev-02.appspot.com/rest/xyz` | `https://api-dev.contabilizei.com.br/importacao-notas-worker-dev-02/rest/xyz` |
| `https://contabilizei-nfe.appspot.com/xyz?x=...` | `https://api.contabilizei.com.br/nfe/xyz?x=...` |

**Bruno**: deixar a URL base numa variável de ambiente (ex: `{{baseUrl}}`) e alternar entre a appspot (com VPN) e a rota pública (sem VPN) trocando só o valor. Coleção do monolito: [[colecao-contabilizeiapp]].

Hosts do gateway: `api-dev.contabilizei.com.br` (dev), `api-stg.contabilizei.com.br` (homologação), `api.contabilizei.com.br` (produção).

## contabilizeiapp

Com VPN: `contabilizeiapp[-<amb>].appspot.com` (default) e `<servico>-dot-contabilizeiapp[-<amb>].appspot.com`.

Em dev, cada ambiente tem seu prefixo, com o sufixo `-dev-0N` no nome do serviço (ex: `https://api-dev.contabilizei.com.br/escrituracao-worker-dev-03`). Em homologação e produção, sem sufixo.

| Serviço | Dev (`api-dev`, N = 01 a 06) | Homologação (`api-stg`) | Produção (`api`) |
| --- | --- | --- | --- |
| default (monolito) | `/contabilizeiapp-dev-0N` | `/contabilizeiapp` | `/contabilizeiapp` |
| importacao-notas-worker | `/importacao-notas-worker-dev-0N` | `/importacao-notas-worker` | `/importacao-notas-worker` |
| importacao-notas-worker-batch | `/importacao-notas-worker-batch-dev-0N` | `/importacao-notas-worker-batch` | `/importacao-notas-worker-batch` |
| importacao-comercio-worker | só `/importacao-comercio-worker-dev-02` e `-dev-05` | `/importacao-comercio-worker` | `/importacao-comercio-worker` |
| escrituracao-worker | `/escrituracao-worker-dev-0N` | `/escrituracao-worker` | `/escrituracao-worker` |
| faturamento-worker | `/faturamento-worker-dev-0N` | `/faturamento-worker` | `/faturamento-worker` |
| crm-web | `/crm-web-dev-0N` | `/crm-web` | `/crm-web` |

Appspot por ambiente: `contabilizeiapp-dev-01` … `contabilizeiapp-dev-06`, `contabilizeiapp-hom`, `contabilizeiapp`.

## contabilizei-nfe

Em dev o prefixo é um só, sem `-dev-0N`.

| Serviço | Dev (`api-dev`) | Homologação (`api-stg`) | Produção (`api`) |
| --- | --- | --- | --- |
| default | `/nfe` | `/nfe` | `/nfe` |
| api | `/nfe-api` | `/nfe-api` | `/nfe-api` |
| worker | `/nfe-worker` | `/nfe-worker` | `/nfe-worker` |
| admin | `/nfe-admin` | `/nfe-admin` | `/nfe-admin` |

Com VPN: `contabilizei-nfe-teste.appspot.com` (dev), `contabilizei-nfe-hom.appspot.com` (hom), `contabilizei-nfe.appspot.com` (prd).

## guias-web (contabilizei-impostos)

Em dev o prefixo é um só: `/guias-web` em `api-dev`, `api-stg` e `api`.

## Erros

- **403 com página HTML**: quem barrou foi a Azion, o caminho ainda não está liberado lá. Mandar no canal a URL chamada para pedirem a liberação ao DevOps. (Para 400 HTML da Azion por conteúdo do body, ver [[azion-waf-bloqueia-body]].)
- **404 com `Error: Not Found`**: resposta do próprio App Engine; conferir o caminho depois do prefixo.
