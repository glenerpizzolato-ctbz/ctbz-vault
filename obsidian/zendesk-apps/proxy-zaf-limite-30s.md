---
name: proxy-zaf-limite-30s
description: "Requisição segura do client.request (ZAF) passa pelo proxy do Zendesk, que corta em ~30s mesmo com timeout maior no app; rota lenta (cache frio, paginação da API do Zendesk) dá erro só na primeira vez"
metadata:
  type: reference
tags:
  - zendesk-apps
  - zaf
  - armadilha
criado_em: 2026-12-07
---

# Proxy do ZAF corta em ~30s

O `client.request` com `secure: true` (JWT assinado pelo proxy) sempre passa pelo proxy do Zendesk (`/api/v2/zendesk_apps_proxy/proxy/apps/secure/…`). Segundo a Developer Advocacy do Zendesk (resposta em fórum, sem valor na referência oficial), requisição segura acima de **30s** não é suportada. O `timeout` do app (ex: 60s) não estende esse limite.

**Sintoma típico:** erro só na primeira vez e depois funciona. O back-end continua a requisição depois que o proxy desiste, preenche o cache e a próxima chamada responde rápido. Nos logs do Kong a requisição aparece com **200** e `request_time` acima de 30s: o erro nunca aparece no back.

**O que fazer:** rota chamada por app precisa responder bem abaixo de 30s. Pré-aquecer caches no boot, renovar em segundo plano, quebrar operações longas em chamadas menores ou responder 202 e consultar depois.

Caso real: [[avisos-mensagens-cache-frio-grupos-guardioes]] (grupos e guardiões do Avisos e Mensagens, 48-60s frios).
