---
name: uptime-kuma-canais-admin
description: "Plano com diagramas para monitorar o atendimento-canais-admin (Cloud Run prd) no Uptime Kuma: recomendado Kuma → Kong (key-auth + acl, consumer uptime-kuma-to-atendimento-canais-admin, chave no header) → Cloud Run; como funciona o consumer (dois saltos, duas credenciais); análise do exemplo do CRM (health do próprio Kong); opções A-D; Fase 3 com upstream-google-id-token"
metadata:
  type: reference
tags:
  - artefatos
  - atendimento-canais-admin
  - uptime-kuma
  - kong
link: https://claude.ai/artifact/EoCZ1m4h7FUBPBMqJqc6mq
arquivo: arquivos/uptime-kuma-canais-admin.html
criado_em: 2026-12-08
atualizado_em: 2026-12-08
retrato: "kong-config origin/master ace919b; atendimento-api-gateway c952f54 (release 0.52.0, cópia local); healthz do admin em prd respondendo 200 sem JWT em 08/12/2026 (!261 ainda não deployado)"
---

# Uptime Kuma no canais-admin

Página do PRD-181635 que explica, com diagramas, como o Uptime Kuma deve chegar ao canais-admin sem expor rota sem autenticação.

- **Recomendado (A)**: Kuma → Azion → Kong do `kong-config` (`api.contabilizei.com.br`, rota pública só do `GET /atendimento-canais-admin/api/healthz`, key-auth no header `x-ctbz-api-gateway-token` + acl) → Cloud Run. O monitor aceita 302 (200-399, max redirects 0) enquanto o healthz exigir JWT.
- **Consumer**: identidade que existe só no Kong (salto Kuma → Kong). O salto Kong → Cloud Run é do IAM do GCP: hoje o run.app é aberto, e na Fase 3 entra o plugin `upstream-google-id-token` + `run.invoker` para a SA do Kong.
- **Exemplo do CRM** (`atendimento.ctbz.com.br/gateway/health/status/ready?auth_token=`): verifica o próprio Kong do `atendimento-api-gateway` (`localhost:8100`), não os backends; chave na query. Vale levar o desenho do Cloud Run fechado atrás de LB e a status page `canais`. Não vale copiar a chave na query.
- **Opções**: B (rota no gateway do CRM), C (segredo validado pelo app no run.app), D (run.app sem chave aceitando 302, ponte até o Kong ficar pronto). O caminho via `admin.ctbz.com.br` (IAP) foi descartado.

Atualizar quando: o !261 for para prd, o MR do kong-config sair, ou a Fase 3 fechar o Cloud Run.

Relacionado: [[plano-uptime-kuma]], [[uptime-kuma-monitorar-servico]], [[queda-429-instancia-unica-2026-12-07]], [[_atendimento-canais-admin-indice|atendimento-canais-admin]].
