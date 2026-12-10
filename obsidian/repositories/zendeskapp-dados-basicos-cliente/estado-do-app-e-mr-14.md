---
name: zendeskapp-dados-basicos-cliente-estado-e-mr-14
description: "zendeskapp-dados-basicos-cliente: o código vivo está no GitLab (Vite + TS, reescrito), o clone local aponta para o Bitbucket antigo; o layout novo (saúde NPS/CSAT/Churn, busca, Jira, Bancários) está só no MR !14, que não vai para a master até a liberação dos apps; rotas e Kong que o app usa"
metadata:
  type: reference
tags:
  - zendeskapp-dados-basicos-cliente
  - kong
repositorio: zendeskapp-dados-basicos-cliente
criado_em: 2026-12-07
---

# Estado do app e o MR !14

Levantado em 07/12/2026 para o [[PRD-180706]] (plano em [[plano-front-avisos-pendencias]]).

## Armadilha: dois repositórios com o mesmo nome

- `~/repositories/zendeskapp-dados-basicos-cliente` tem `origin` no **Bitbucket** (`contabilizei-ninjas`): versão antiga em JS/webpack (React 16, Accordion do Garden, `relacionamento/zendesk/apps/api/especificidades|minuciosos/{idEmpresa}` no Kong legado `atendimento(-dev).ctbz.com.br`). Branch local `feat/PRD-103934`.
- O código vivo é o GitLab `ctbz/atendimento/geral/zendeskapp-dados-basicos-cliente`: reescrito em Vite + TS + Garden 9 (pnpm, vitest), `baseUrl` `https://api(-dev).contabilizei.com.br` (kong-config), app_id dev 1310457. Antes de abrir worktree, reclonar do GitLab (ou trocar o `origin`).
- Existe também o GitLab `zendeskapp-dados-cliente` (outro app, webpack, notas fiscais/impostos/mensalidade), parado desde 05/11/2026.

## MR !14 é a base do layout novo

- [!14](https://gitlab.com/ctbz/atendimento/geral/zendeskapp-dados-basicos-cliente/-/merge_requests/14) `feature/PRD-171220-avisos-pendencias-app` (Bruno da Silva Pontes; PRD-171216, PRD-180852, ATD-104): cabeçalho com ícones (Acessos, Memória, Buscar), linha de saúde NPS/CSAT/Churn, Jira em andamento, Dados Básicos/Responsável/Certificado no Figma "Delivery", Dados Bancários, busca no app e altura do iframe pelo conteúdo. Fica fora da `master` até os apps serem liberados para produção.
- O !14 **removeu** o botão Avisos Críticos (modal por `avisosCriticosUrl` + `/avisos/resumo`) em 26/11: "o time de Canais vai construir essa área". A área de Avisos e Pendências do PRD-180706 sai encadeada nele.
- Estrutura do !14: `TelaCliente.tsx` controla as vistas (dados, memória, acessos) com cabeçalho e saúde fixos; `DadosClientePage.tsx` monta os blocos (`blocosCliente.tsx`) e a busca (`buscaBlocos.ts`, `lib/busca.ts`); dados por `useCarga` (uma chamada por abertura, "Tentar de novo" refaz).

## Clone local e área de Avisos e Pendências (atualizado em 07/12/2026)

- O clone em `~/repositories/zendeskapp-dados-basicos-cliente` agora é o do GitLab. O antigo do Bitbucket foi renomeado para `~/repositories/zendeskapp-dados-basicos-cliente-bitbucket`.
- A área do [[PRD-180706]] fica em `src/app/modules/AvisosPendencias/`:
  - `LinhaAvisos` é a linha da Tela 1;
  - `TelaAvisos` e `ListaPendencias` montam a Tela 2;
  - `Mensagens` traz as abas do Garden;
  - `Especificidades` traz o Minucioso e a Complexidade;
  - `blocoAvisos` monta os resultados da busca, um `Bloco` com `apenasNaBusca`.
- A `TelaCliente` ganhou a vista `avisos`, com Esc e foco, e o `AbrirAvisosContext`.
- Os hooks ficam na `DadosClientePage`: `usePendencias` roda na abertura do app; `useMensagens` e `useEspecificidades` rodam na primeira abertura da Tela 2 ou da busca.
- Para ver a tela fora do Zendesk, monte uma prévia descartável:
  - uma pasta `.preview/` com um `vite.config.ts` cujo alias troca `DadosClienteApiProvider`, `EnvironmentConfigProvider` e `ClientProvider` por stubs que devolvem `criarDadosClienteApiMock()`;
  - um `main.tsx` que envolve a `DadosClientePage` com o `AuthServiceContext.Provider` e o `ThemeProvider`;
  - rodar `./node_modules/.bin/vite --config .preview/vite.config.ts` e apagar a pasta depois.

## Rotas e Kong

- Todas as chamadas do app vão para `{baseUrl}/zendesk/atendimento/zendesk/apps/<app>/api/v1/zendeskapps/<app>/…` (`HUB_EFICIENCIA_API_PATH` em `dadosClienteApi.ts`).
- No `kong-config`, a rota dos apps (dev `atendimento-zendesk-web.yaml`, prd `atendimento-zendesk.yaml`) libera os prefixos `/api/v1/zendeskapps/hub-eficiencia` e `/api/v1/zendeskapps/warnings-and-messages` com o mesmo consumer: o Dados do Cliente consegue chamar a consulta do Avisos e Mensagens sem mudança no Kong.
- Não há rota do relacionamento-service para o consumer dos apps no kong-config; a `relacionamento/zendesk/apps` só existe no `atendimento-api-gateway` (Kong legado), usada pelo app antigo que ainda está em prd (ver abaixo). No atendimento-zendesk, o Reputacional do `/resumo` está desligado (`ReputacionalNaoConfigurado`, D-16).

## Especificidades: removidas na reescrita (conferido em 07/12/2026)

- O app chamava o relacionamento-service desde o commit `101e78d` (fev/2025): `especificidades.service.js` com `GET relacionamento/zendesk/apps/api/especificidades/{idEmpresa}` (`complexas`, `reputacionais`, cada um com `descritor.descricao`) e `GET …/minuciosos/{idEmpresa}` (objeto por área, itens com `area.area`, `macrotema.macrotema`, `microtema.microtema`), exibidos na aba **Relacionamento** pelo `components/Especificidades.js` (Reputacional, Complexa, Especificidades). O `idEmpresa` vinha de `atendimento/zendesk/apps/dados-cliente/atendimento/v2/apps/dados-cliente/dados-basicos/{cnpj}` (crm-web). Último commit com o código antigo: `2207d08` (28/09/2026).
- A reescrita `f4400f4` (28/10/2026, Bruno Pontes) tirou essas chamadas e trocou o app_id para `0` em prd ("o app novo é criado à parte e o atual fica no ar"); dev passou para o app 1310457. **O app de prd (1024505) ainda é o antigo**, com a aba Relacionamento funcionando pelo Kong legado `atendimento.ctbz.com.br`.
- A rota `relacionamento/zendesk/apps/api/...` responde 401 sem JWT em `atendimento(-dev).ctbz.com.br` (rota no ar). Em `api(-dev).contabilizei.com.br` ela responde `No API key found in request`, o mesmo de um caminho inexistente (a rota JWT dos apps responde `Unauthorized`): não existe no kong-config. O hub-eficiencia não expõe `idEmpresa`.
- Para resgatar no app novo: chamar o Kong legado (segunda base URL), criar a rota no kong-config, ou proxy no hub-eficiencia (recomendado no [[plano-front-avisos-pendencias]]).

## Deploy em dev: cada MR publica no mesmo app

A pipeline de **todo MR** do repositório publica no app de dev (1024504, o do `zcli.apps.config.dev.json`), sem ambiente separado por branch. A última pipeline a rodar é a que fica no ar. Antes de testar no Zendesk de dev, confira no GitLab (`glab api "projects/:id/deployments?order_by=created_at&sort=desc&per_page=5"`) qual `ref`/`sha` foi o último publicado com `success`. Se não for o do MR que você quer testar, rode o deploy dele de novo. Em 07/12/2026, o `refs/merge-requests/21/head` (`1635481`) ficou no ar. Em 10/12/2026, `83c9852` (contagem do título).

- **O `deploy-dev` é manual** na pipeline do MR: depois da pipeline verde, é preciso dar play no job (`glab api -X POST projects/:id/jobs/<id>/play`).
- **Tickets de dev para homologar Avisos e Pendências** (SandBoxZD `contabilizei1637606740`): 17384 (3 pendências, Minucioso e Complexidade preenchidos), 2251 (5 pendências; em 10/12/2026 a rota de mensagens para o cliente falhava sempre nele), 2594 ("Nada registrado").

- **Cache depois do deploy:** a aba do ticket que já estava aberta pode continuar com o bundle antigo, e o botão de recarregar do app (↻) não resolve. Para pegar a versão nova, é preciso recarregar a página do ticket (navegar de novo para a URL). Visto em 08/12/2026: o destaque da busca só apareceu depois disso.
