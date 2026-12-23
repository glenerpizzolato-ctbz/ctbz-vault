---
name: uptime-kuma-monitorar-servico
description: Como cadastrar um serviço no Uptime Kuma (uptime-kuma.ctbz.com.br) seguindo o padrão do experts-service - healthz pelo Kong com consumer dedicado uptime-kuma-to-<serviço> e key-auth, sem abrir o serviço para a internet
metadata:
  type: reference
tags: [infra, uptime-kuma, kong, monitoramento]
---

# Monitorar um serviço no Uptime Kuma

O Uptime Kuma fica em `https://uptime-kuma.ctbz.com.br` (status page do time: `/status/experts`), atrás do Cloudflare Access: sem sessão volta 302, e não há API aberta nem monitores como código. O monitor é cadastrado pela tela, por quem tem login de edição, ou por chamado ao SRE ("Criação / Configuração de Monitoramento (Uptime Kuma)", SLA de 2 dias úteis).

## Padrão (exemplo: experts-service)

- O serviço **não fica exposto direto na internet**: o experts-service roda no GKE com `SERVICE_TYPE: ClusterIP` e só sai pelo Kong (`api.contabilizei.com.br/experts-service`), com `key-auth` + `acl` na rota (o `/view` usa JWT do Keycloak na própria aplicação).
- O Kuma chama o healthz **pelo Kong**: `GET https://api.contabilizei.com.br/experts-service/healthz` com o header `x-ctbz-api-gateway-token` (ou `access_token`). Sem a chave, o Kong devolve `401 No API key found in request`.
- Cada serviço tem um **consumer dedicado ao Kuma** no `kong-config` (`prd/.../<serviço>.yaml`):

  ```yaml
  consumers:
    - username: uptime-kuma-to-experts-service
      acls:
        - group: experts-service
      keyauth_credentials:
        - key: '${{ env "DECK_UPTIME_KUMA_TO_EXPERTS_SERVICE" }}'
      tags:
        - experts-service
  ```

  O valor da chave nunca entra no arquivo: a variável `DECK_*` é cadastrada pelo time de DevOps (README do `kong-config`). Os consumers do Kuma dos serviços de Experts entraram no commit `dcddd88` (Igor, 26/12/2025): experts-service, experts-ms-nps, ms-relatorio-faturamento, relacionamento-service, contabilizei-agents, mcp-notas-fiscais e ticketing-service. Outros domínios seguem o mesmo nome (`uptime-kuma-to-codigos-tributarios`, `-to-microservico-cep` etc.).
- A coleção Bruno do experts-service tem a chave do Kuma como alternativa no ambiente prd (`~kong_token: {{process.env.kong_token_prd_uptime_kuma}}`) e a requisição `infra/healthz.bru`.
- Variação (microservico-cep): a rota de health só no FQDN interno, com autenticação apenas para o consumer do Kuma.

## Passo a passo para um serviço novo

1. **Nunca liberar rota sem autenticação num serviço alcançável pela internet** (ex.: Cloud Run com `ALLOW_UNAUTHENTICATED` e `INGRESS: all`). Nesse caso o healthz continua exigindo JWT e o monitor aceita o 302 (`200-399`, max redirects 0). Um healthz sem JWT só vale quando o serviço é alcançável apenas pelo Kong (GKE `ClusterIP`, ou Cloud Run fechado com `run.invoker` para o Kong).
2. No `kong-config`, ter o service/route público em `api.contabilizei.com.br` com `key-auth` + `acl` e adicionar o consumer `uptime-kuma-to-<serviço>` com `DECK_UPTIME_KUMA_TO_<SERVIÇO>`.
3. A pipeline da `master` do kong-config cria a variável `DECK_*` nova sozinha, após o merge. Guardar a chave no Passbolt do time; nunca colar o valor em card, chamado ou chat.
4. No Kuma, monitor HTTP(s) na URL do Kong com o header da chave, intervalo de 60 s, retries 3, timeout 10 s, códigos 200-299 e notificação no Google Chat do time; incluir na status page `experts`.

## Exemplo do CRM: health do gateway com auth_token na query

A status page `canais` tem o monitor `https://atendimento.ctbz.com.br/gateway/health/status/ready?auth_token=…`. No `atendimento-api-gateway` (Bitbucket, `config/kong-template-prod.yaml`) a rota `/gateway/health` vai para `http://localhost:8100` com `kong-path-allow /status/ready`, `key-auth` (`auth_token`, consumer `gcp-auth-token`) e `acl gcp`: é o **status do próprio Kong**, não dos backends atrás dele. O gateway é um Cloud Run com `--allow-unauthenticated --ingress=internal-and-cloud-load-balancing` atrás do LB do `atendimento.ctbz.com.br`. Sem a chave, responde `401 No API key found in request` (header `x-kong-response-latency`).

- O que vale copiar: Cloud Run fechado atrás de LB e rota de health com key-auth + acl liberando um único path.
- O que não copiar: a chave na query (`key_in_query` é o padrão do key-auth), que vai para os logs do LB/Kong/Cloud Logging. O Kuma aceita header, então usar `key_in_query: false`.
- Para monitorar um serviço, a rota tem que chegar no healthz dele, não no status do gateway.

## Cloud Run fechado atrás do Kong

Os Cloud Run sem `allUsers` de crosssell (`central-documentos-ps`, `integrador-crm-hubspot`, `pool-portal-corretor`) usam no service do `kong-config` o plugin `upstream-google-id-token` (`id_token_cache_ttl: 3500`): o Kong gera um ID token com a própria SA e manda no salto até o run.app, que precisa de `roles/run.invoker` para essa SA. O consumer do Kuma não muda.

## Rota de saúde no Kong: grupo próprio e host interno

Modelo atual: `zendesk-agents` (e os três serviços do kong-config !798, !799 e !800). A rota `<serviço>.health.route` tem regex exata (`~/<serviço>/healthz$`), `regex_priority: 10`, `GET`/`HEAD`, só o host `api-gateway.ctbz.<amb>` e ACL no grupo `<serviço>-health`. O consumer do Kuma recebe só esse grupo, e o do Bruno também o recebe. No padrão antigo (experts-service, acima) a chave do Kuma abre todas as rotas do serviço.

## Cloud Run: `/healthz` não chega ao app, `/livez` chega

Testado em 2026-12-23 em serviços públicos: `/healthz` devolve o 404 em HTML do Google, e `/livez` chega ao app. O zezu-core 0.17 já serve a `/livez`, mas ela não testa dependências (banco etc.). Serviço com ingress interno devolve 404 vazio em **qualquer** rota chamada de fora, o que não quer dizer que a rota não existe.

## Host público exige a Azion

Declarar `api.contabilizei.com.br` no `hosts` só configura o Kong. A Azion só repassa os `path_prefix` liberados na regra `kong-<squad>` e na exceção do "403: Check Authorization Token"; quem cria é o DevOps (`update_azion_rules.py`). Um 403 em HTML quer dizer que a Azion ainda barra, e um 401 em JSON quer dizer que o Kong respondeu (README do `kong-config`, seção 9).

Caso concreto: [[queda-429-instancia-unica-2026-12-07]] (atendimento-canais-admin, Cloud Run com `ALLOW_UNAUTHENTICATED` e `INGRESS: all`).

O que já está monitorado e o que falta: [[uptime-kuma-monitores]] e [[grafana-alertas-experts-canais]].
