---
name: plano-uptime-kuma-atendimento-canais-admin
description: Plano para monitorar o atendimento-canais-admin de prd no Uptime Kuma sem expor rota sem autenticação - healthz fechado (!261), rota no Kong com key-auth e consumer uptime-kuma-to-atendimento-canais-admin, monitor aceitando o 302 e, depois, Cloud Run fechado só para o Kong
metadata:
  type: project
tags: [atendimento-canais-admin, uptime-kuma, kong, monitoramento, PRD-181542]
criado_em: 2026-12-08
---

# Plano: Uptime Kuma para o atendimento-canais-admin (prd)

Origem: queda de 07/12/2026 ([[queda-429-instancia-unica-2026-12-07]], card PRD-181542). Os alertas do Cloud Monitoring foram descartados (!260) e o monitoramento de disponibilidade vai para o Uptime Kuma (`https://uptime-kuma.ctbz.com.br/status/experts`), no padrão do experts-service ([[uptime-kuma-monitorar-servico]]).

**Regra que manda no plano:** nenhuma rota pode ficar exposta para a internet sem autenticação. O Cloud Run de prd está com `INGRESS: all` e `ALLOW_UNAUTHENTICATED: true`, então a URL `*.run.app` é pública. Ela pula o IAP do `admin.ctbz.com.br` e fica protegida só pelo JWT do `guardiaoMiddleware`. Por isso o monitor **não** pode chamar o `*.run.app` com uma rota liberada.

Card: [[PRD-181635]] (feature do BahCode `f1796742660125`).

## Fase 0: fechar o healthz (em andamento)

- [atendimento-canais-admin!261](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/261), sub-task PRD-181630: reverte o `fix(auth): healthz responde sem JWT` do !259. O healthz volta a exigir JWT e, sem token, responde 302 para o login.
- As probes do Cloud Run (pipeline!3793) seguem funcionando, porque aceitam qualquer 2XX ou 3XX ("Any 2XX or 3XX response is a success"). Uma instância com o event loop travado continua falhando por timeout.
- Conferir depois do deploy: `curl -i https://atendimento-canais-admin-prd-852985851006.us-central1.run.app/api/atendimento-canais/api/healthz` → 302, e a revisão nova no ar.

## Fase 1: rota no Kong + consumer do Kuma

MR no `kong-config`, no arquivo `prd/atendimento-canais/atendimento-canais-admin/atendimento-canais-admin.yml`:

1. **Upstream para o Cloud Run**. Hoje ele aponta para `atendimento-canais-admin.atendimento-canais-prd.svc.cluster.local:80`, um resto do GKE. Trocar para `atendimento-canais-admin-prd-852985851006.us-central1.run.app:443`, com o service em `protocol: https`, `port: 443` e a rota com `preserve_host: false`, no mesmo formato do `prd/aquisicao-ia/cia-backend/cia-backend.yaml`. Antes, conferir se alguém usa a rota interna atual (`api-gateway.ctbz.prd/atendimento-canais-admin`).
2. **Rota pública só do healthz**: host `api.contabilizei.com.br`, path `/atendimento-canais-admin/api/healthz` (com o `path` do service `/api/atendimento-canais` e o `path-prefix`), método `GET` e plugins `key-auth` (header `x-ctbz-api-gateway-token`) e `acl` (`allow: [atendimento-canais-admin]`). Nenhuma outra rota do admin vai para o host público.
3. **Consumer**:
   ```yaml
   consumers:
     - username: uptime-kuma-to-atendimento-canais-admin
       acls:
         - group: atendimento-canais-admin
       keyauth_credentials:
         - key: '${{ env "DECK_UPTIME_KUMA_TO_ATENDIMENTO_CANAIS_ADMIN" }}'
       tags:
         - atendimento-canais-admin
   ```
4. **Pedir ao DevOps** o valor da `DECK_UPTIME_KUMA_TO_ATENDIMENTO_CANAIS_ADMIN` (README do `kong-config`) e guardar a chave no cofre do time.
5. Validar: sem chave → `401 No API key found in request`; com a chave → 302 do app (prova que o Kong chegou no Cloud Run e o event loop respondeu).

## Fase 2: monitor no Uptime Kuma

Cadastro pela tela, por quem tem login de edição, ou por chamado ao SRE ("Criação / Configuração de Monitoramento (Uptime Kuma)", SLA de 2 dias úteis).

| Campo | Valor |
| --- | --- |
| Tipo | HTTP(s) |
| Nome | `atendimento-canais-admin prd: healthz` |
| URL | `https://api.contabilizei.com.br/atendimento-canais-admin/api/healthz` |
| Header | `x-ctbz-api-gateway-token: <chave do consumer>` |
| Max redirects | `0` (não seguir para o login) |
| Accepted status codes | `200-399` (o app responde 302 enquanto o healthz exigir JWT) |
| Intervalo / retries / timeout | 60 s / 3 (retry a cada 60 s, ~3 min para alertar) / 10 s |
| Notificação | Google Chat do space de alertas de Canais |
| Status page | grupo do time em `experts` |
| Descrição | recuperar re-executando o job `cloudrun-deploy-prd` do último pipeline verde da master |

O que o monitor pega: 429 do Cloud Run ("no available instance"), 5xx, timeout (instância travada) e falha do Kong. O que não pega: os crashes por falta de memória, porque a instância volta em segundos.

## Fase 3 (card próprio): fechar o Cloud Run

- `INGRESS: internal-and-cloud-load-balancing` e `ALLOW_UNAUTHENTICATED: false` no `pipeline`, e `roles/run.invoker` para a SA dos nós do Kong de prd e para o LB/IAP do `admin.ctbz.com.br`, como no crosssell-planosaude (central-documentos sem `allUsers`). Testar o acesso pelo IAP antes de prd.
- Com o Cloud Run fechado, o `*.run.app` deixa de ser público. Só então dá para discutir um healthz que responda 200, alcançável apenas pelo Kong com key-auth. Até lá, o monitor aceita o 302.

## Pendências e donos

- [ ] Merge e deploy do !261 (Fase 0)
- [ ] MR no `kong-config` (Fase 1)
- [ ] Variável `DECK_*` com o DevOps
- [ ] Monitor no Kuma (Fase 2)
- [ ] Card para fechar o Cloud Run (Fase 3)

## Revisão de 08/12/2026

- Artefato com diagramas e opções (A: kong-config + consumer, recomendada; B: gateway do CRM; C: segredo no app; D: run.app aceitando 302 como ponte): [[uptime-kuma-canais-admin]].
- O monitor entra na status page **`canais`** (`/status/canais`), onde já está o do gateway do CRM, e não na `experts`.
- O exemplo do CRM (`atendimento.ctbz.com.br/gateway/health/status/ready?auth_token=`) verifica o próprio Kong do `atendimento-api-gateway`, não um backend, e usa a chave na query. Por isso não serve de modelo para a chave (detalhes em [[uptime-kuma-monitorar-servico]]).
- Fase 1: o host público exige que o DevOps libere o `path_prefix` na Azion, além da `DECK_*`. Fase 3: no `kong-config`, o plugin `upstream-google-id-token` (como no `central-documentos-ps`).
- Em 08/12/2026 o healthz do run.app ainda respondia **200 sem JWT** (o !261 não estava em prd).

- **Concluído em 08/12/2026**: o monitor do Uptime Kuma foi criado por Thiago Geovane dos Santos (DevOps), com evidências no Google Chat (https://chat.google.com/room/AAQACLN-t_4/dVY_z2tuNXs/dVY_z2tuNXs?cls=10). O PRD-181635 virou Demanda Técnica e foi para Concluído. Pendente: card da Fase 3 (fechar o Cloud Run).
