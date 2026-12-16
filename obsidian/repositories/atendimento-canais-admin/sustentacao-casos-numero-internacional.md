---
name: sustentacao-casos-numero-internacional
description: "Aba Sustentação (casos guiados para o atendimento) e o Caso 1, número internacional: análise, aplicação com ticket Zendesk, nota interna, auditoria AUD-xxxxxx, permissões e como testar"
metadata:
  type: reference
tags:
  - atendimento-canais-admin
  - sustentacao
  - auditoria
jira: PRD-182943
criado_em: 2026-12-16
---

# Sustentação: casos guiados e Caso 1 (número internacional)

Desde o PRD-182943 (branch `feat/PRD-182943`) o menu tem duas seções: **Sustentação** (casos guiados para o time de atendimento, `/sustentacao/casos`) e **Sustentação (Interno)** (as telas antigas, só para o time de Canais).

## Onde fica

- Front: `src/routes/sustentacao/casos/` (início e `numero-internacional`). A seção Sustentação tem um item só, então o menu a mostra como link direto (sem dropdown).
- Servidor: `src/server/domains/sustentacao-casos/` (`numero-internacional.analise.ts` com as regras, `sustentacao-casos.http.ts`, `sustentacao-casos.audit.ts`, `pais-do-telefone.ts`).
- API: `POST /api/sustentacao/casos/numero-internacional.analise` (leitura), `POST /api/sustentacao/casos/numero-internacional` (aplicar, chave de edição).
- Chaves: `sustentacao.casos` (leitura, menu) e `sustentacao.casos.editar` (aplicar). Nasceram com `groups`/`emails` vazios no `access-config.json`: sem concessão, só master entra.
- Tutorial: componente compartilhado `src/components/Tutorial.tsx` (o mesmo da Comunicação pós-incidente, extraído), com chave no localStorage por etapa.

## Regras da análise (ordem)

1. CNPJ não achado na elegibilidade do experts-nfs (404) → orientar.
2. Elegibilidade `INELEGIVEL` → atenção com o motivo (aproxima "contrato encerrado"), não bloqueia.
3. Número `+55` → orientar (cadastrar na ficha do contato).
4. Número já em outra empresa (`buscarFlag` do tel-internacional) → PRC com o conflito.
5. Já nesta empresa → orientar (teste de bloqueio, senão PRC).
6. Senão segue: confirmar dígito a dígito, ticket (5 a 9 dígitos, `#` opcional), motivo opcional, aceite do antes/depois.

A aplicação refaz a análise no servidor, confere o ticket com `GET /api/v2/tickets/:id` da Zendesk (404 vira 422 e auditoria `bloqueado`), inclui o número no atendimento-zendesk, audita `ok` com o registro `AUD-` + 6 hex e só então põe a nota interna no ticket (best effort: falha não desfaz, a tela avisa).

## Auditoria

Não há tela própria: os registros ficam em Configurações › Auditoria (`/admin/auditoria`, chave `admin.auditoria`), domínio `sustentacao-casos` rotulado "Casos de sustentação" na coleção `auditoria` (ver [[auditoria]]). O `AUD-xxxxxx` vai no `resumo` para a busca da tela achá-lo. O "Ver na auditoria" do fim do caso só aparece para quem tem `admin.auditoria`.

## Armadilhas

- **`npm run dev` não hidratava** (de 08/12/2026 até o fix na `feat/PRD-182943`): o `import { AsyncLocalStorage } from "node:async_hooks"` no `request-context.ts`, que o `start.ts` leva também para o browser, lança ao avaliar o módulo no `vite dev` e nenhum clique funciona (o build não sofre). A correção é `import * as asyncHooks` lido só na chamada. Sintoma no console: `Module "node:async_hooks" has been externalized for browser compatibility`.
- **experts-nfs local dá timeout**: o `.env` aponta para o Cloud Run privado; a análise local cai no erro "Não foi possível consultar a plataforma".
- O painel de telefone internacional saiu da ficha de opt-out da empresa (Contatos); as rotas `/api/contatos/telefones-internacionais` continuam, sem uso na UI (remoção de número só pela API).
