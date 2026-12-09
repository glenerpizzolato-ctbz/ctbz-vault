---
name: e2e-local-com-zaf-falso
description: "Como rodar o app zendeskapp-dados-basicos-cliente no Vite local com um ZAF client falso no Playwright, para simular respostas, status e demora das rotas, que o DevTools do iframe no Zendesk não permite"
metadata:
  type: reference
tags:
  - zendeskapp-dados-basicos-cliente
  - playwright
  - testes
atualizado_em: 2026-12-08
---

# E2E local com ZAF client falso

No Zendesk, o DevTools não alcança o iframe do app. Por isso, override, bloqueio e throttling de rota não funcionam lá. A alternativa que funcionou no PRD-181475 (10 casos simulados em 08/12/2026):

1. Subir o Vite: `./node_modules/.bin/vite --port 3471 --strictPort`. A porta 3000 costuma estar ocupada, e o root do Vite é `src/`.
2. No Playwright, devolver um corpo vazio para `**/zaf_sdk.min.js` e injetar `addInitScript({ path: 'zaf-stub.js' })`. O stub define `window.ZAFClient.init(cb)` com:
   - `metadata()` com `apiMock: 'false'`;
   - `get()` com `currentUser`, `ticket.id` e `ticket.organization.organizationFields.cnpj`;
   - `on`/`invoke` vazios;
   - `request(opts)`, que responde por rota a partir de `localStorage['e2e-cenario']` (body, status e delay).
3. Para trocar de cenário, gravar o `localStorage` e recarregar. O stub lê o cenário só no carregamento, então um "Tentar de novo" continua recebendo a resposta do cenário antigo.
4. Usar a largura da barra lateral (`browser_resize` para 380 px). Com o `setViewportSize` dentro do `run_code`, a página do MCP fechou.

O stub de referência fica em `~/Downloads/tests/e2e-PRD-181475/playwright/zaf-stub.js` (fora do repositório). As rotas que não são de Avisos e Pendências recebem 404, e o app mostra "Sem informação".
