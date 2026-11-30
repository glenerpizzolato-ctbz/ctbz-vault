---
name: erros-da-api-no-client-request
description: "Erro da API do atendimento-zendesk lido num app Zendesk pelo client.request do ZAF: o código vem no envelope errors[0].details e o corpo pode chegar só em responseText; ler os dois, senão toda mensagem específica vira a genérica"
metadata:
  type: reference
tags:
  - zendesk-apps
  - zaf
criado_em: 2026-11-30
---

# Erros da API no `client.request` do ZAF

**Sintoma:** dentro do Zendesk, o app mostra sempre a mensagem genérica ("Não foi possível conferir agora"), embora a API responda com o código certo (400 `valor_invalido`, 404 `cnpj_nao_encontrado`, 409…). Localmente, com client falso, funciona, e os testes passam.

**Causa:** duas coisas juntas.

1. O atendimento-zendesk (e as APIs que passam pelo filtro de exceção padrão) devolve o erro num **envelope**: `{"errors":[{"code":"404","title":"NOT_FOUND","path":…,"details":{"codigo":"cnpj_nao_encontrado","mensagem":"CNPJ não encontrado."},"traceId":…}]}`. O `codigo` e a `mensagem` ficam em `errors[0].details`, não no topo.
2. A falha do `client.request` pode trazer o corpo só em `responseText` (texto), sem `responseJSON`.

**Correção** (zendeskapp-warnings-and-messages !9):
- interpretar o `responseText` como JSON quando não há `responseJSON`;
- ler o código dentro de `errors[0].details`, aceitando também o corpo direto.

Faça a API falsa e o client falso dos testes devolverem o mesmo formato do Zendesk, só `responseText` com o envelope, para os testes de tela pegarem a regressão.

**Como diagnosticar sem mexer no código:** as chamadas do app passam pelo proxy da página principal (`/api/v2/zendesk_apps_proxy/proxy/apps/secure/…`), e o status real aparece na aba Rede (ou no `read_network_requests` do claude-in-chrome). O corpo do envelope aparece chamando a API direto pelo Kong com o JWT dos apps (ver [[autenticacao-kong-jwt]]).

Visto no E2E das telas de Avisos e Mensagens ([[plano-testes-e2e-telas]], defeito DT4).
