---
name: sustentacao-casos-numero-internacional
description: "Aba Sustentação (casos guiados para o atendimento) e o Caso 1, número internacional: análise, aplicação com ticket Zendesk, auditoria AUD-xxxxxxxx com metadados, permissões e como testar"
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
- API: `POST /api/sustentacao/casos/numero-internacional.analise` (leitura), `POST /api/sustentacao/casos/numero-internacional` (aplicar). As duas aceitam a chave da Sustentação inteira ou a do caso.
- Chaves (desde 2026-12-16, MRs !283/!284): **uma por funcionalidade, sem separar abrir de aplicar**, por decisão do Glener (leitura × edição ficou granular demais, desvio consciente da ADR-002). `sustentacao.casos` libera a Sustentação inteira (todos os casos, inclusive os futuros); `sustentacao.casos.numero-internacional` libera só esse caso, inteiro. Caso novo ganha a sua chave em `src/lib/auth/sustentacao-casos.ts` (`CASOS_SUSTENTACAO`); rota, `POLITICAS_API`, handler e UI aceitam a global ou a do caso (`chavesDoCaso`), e o item do menu usa `qualquer` para aparecer a quem tem só a chave de um caso. `sustentacao.casos.editar` foi removida (ninguém tinha concessão em dev/prd, conferido no Firestore `canais-admin`). Sem concessão, só master entra.
- Tutorial: componente compartilhado `src/components/Tutorial.tsx` (o mesmo da Comunicação pós-incidente, extraído), com chave no localStorage por etapa.

## Regras da análise (ordem)

1. CNPJ não achado na elegibilidade do experts-nfs (404) → orientar.
2. Elegibilidade `INELEGIVEL` → atenção com o motivo (aproxima "contrato encerrado"), não bloqueia.
3. Número `+55` → orientar (cadastrar na ficha do contato).
4. Número já em outra empresa (`buscarFlag` do tel-internacional) → PRC com o conflito.
5. Já nesta empresa → orientar (teste de bloqueio, senão PRC).
6. Senão segue: confirmar dígito a dígito, ticket (5 a 9 dígitos, `#` opcional), motivo opcional, aceite do antes/depois.

A aplicação refaz a análise no servidor, confere o ticket com `GET /api/v2/tickets/:id` da Zendesk (404 vira 422 e auditoria `bloqueado`), inclui o número no atendimento-zendesk, audita `ok` com o registro `AUD-` + 8 hex. Nada é escrito no ticket: a nota interna foi removida em 2026-12-16, a pedido do dev; só a referência do ticket fica na auditoria.

## Auditoria

Não há tela própria: os registros ficam em Configurações › Auditoria (`/admin/auditoria`, chave `admin.auditoria`), domínio `sustentacao-casos` rotulado "Casos de sustentação" na coleção `auditoria` (ver [[auditoria]]). O `AUD-xxxxxxxx` vai no `resumo` para a busca da tela achá-lo. Desde 2026-12-16 o registro guarda o que o protótipo mostrava na chave reservada `detalhes.metadados` (`{rotulo, valor, link?}`, link só http/https), criada no `src/server/audit.ts` para qualquer domínio: Registro, Caso, Ticket Zendesk (com link), Número, País, Base, Motivo e "Por que não foi feito" (bloqueio/erro). A empresa vai em `envolvidos` e a inclusão em `alteracoes`. A tela geral mostra os metadados no bloco "Informações do registro" da linha expandida e busca pelos valores. O "Ver na auditoria" do fim do caso só aparece para quem tem `admin.auditoria`.

## Armadilhas

- **`npm run dev` não hidratava** (de 08/12/2026 até o fix na `feat/PRD-182943`): o `import { AsyncLocalStorage } from "node:async_hooks"` no `request-context.ts`, que o `start.ts` leva também para o browser, lança ao avaliar o módulo no `vite dev` e nenhum clique funciona (o build não sofre). A correção é `import * as asyncHooks` lido só na chamada. Sintoma no console: `Module "node:async_hooks" has been externalized for browser compatibility`.
- **experts-nfs local dá timeout**: o `.env` aponta para o Cloud Run privado; a análise local cai no erro "Não foi possível consultar a plataforma".
- O painel de telefone internacional saiu da ficha de opt-out da empresa (Contatos) e o `POST /api/contatos/telefones-internacionais` foi removido; só o `DELETE` continua, sem uso na UI.
- **Caminho do `/find`**: o `tel-internacional.api.ts` (herdado do scriptbook) chamava `<base>/bots/whatsapp/...` sem o `/api/v1`; o gateway só tem `/zendesk/api/v1/bots/whatsapp/fluxos/experts/flags/tel-internacional`. Corrigido no !282 (2026-12-16).
- **Dev sem a integração**: em 2026-12-16 a `ATENDIMENTO_ZENDESK_API_KEY` do Cloud Run de dev era recusada pelo Kong (401 sem consumer, também no `login-guardiao`), e a análise com número estrangeiro cai em "Não foi possível consultar a plataforma". Testes em [[sustentacao-numero-internacional-testes]].
- **Acesso em dev**: `https://admin-dev-02.ctbz.com.br/api/atendimento-canais/...`; o Cloud Run direto redireciona para o admin de prd.
