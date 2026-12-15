---
name: rodar-e-testar-zendeskapp-concierge
description: "Como instalar, testar (vitest), lintar, buildar e rodar o zendeskapp-concierge dentro do Zendesk de dev com zcli apps:server, apontando para o BFF de dev, e como exercitar cada ação (sessão, emitir/cancelar/PDF/recorrência de NF, recálculo de guia); resultado real dos comandos em 2026-12-14"
metadata:
  type: reference
tags:
  - zendeskapp-concierge
  - testes
  - zcli
repositorio: zendeskapp-concierge
criado_em: 2026-12-14
retrato: "master 0cec23e (2026-12-14), Node 22.19 local (o .tool-versions pede 20.11.1)"
---

# zendeskapp-concierge: rodar e testar

O que o app faz está em [[visao-geral-zendeskapp-concierge]]. Regras comuns a todos os apps (secrets, zcli, Kong) em [[_zendesk-apps-indice|zendesk-apps]].

## Pré-requisitos

- Node 20 (`.tool-versions` 20.11.1; rodou bem no 22.19). npm (há `package-lock.json`; o README fala em yarn, mas o lock é do npm).
- `@zendesk/zcli` vem nas devDependencies (`npx zcli`); `zcli login -i` na instância de dev `contabilizei1637606740` para o `apps:server`.
- Acesso de agente no Zendesk de dev, com o app instalado lá (app_id 1036705).

## Comandos (resultado real em 2026-12-14)

| Comando | O que faz | Resultado |
| --- | --- | --- |
| `npm ci` | instala | ok (o `node_modules` do clone estava incompleto: sem `vite` e sem `rspack`, e os testes falhavam com `Cannot find package 'vite'`; o `npm ci` resolveu) |
| `npx vitest run` (`npm test`) | 111 arquivos em `spec/` (jsdom) | **1664 testes passaram**, ~26 s |
| `npm run test:cov` | com cobertura | não rodado |
| `npm run lint:ci` | eslint + prettier --check | **ok** (com o `node_modules` velho dava 15 erros `Definition for rule 'react-hooks/set-state-in-effect' was not found`) |
| `npm run build:dev` | rspack development em `dist/` | **ok**, 8,5 s |
| `npm run build:prod` | build + `config:prod` | não rodado |

O `dist/` e o `.env` são gitignored; o `git status` ficou limpo.

## Rodar dentro do Zendesk de dev

1. `cp .env.example .env` com `ENV=localhost`. O `.env.example` só tem `ENV` e `JWT_SECRET_KEY`, mas o template `environments/zcli.apps.config.dev.json` também usa `${FIREBASE_API_KEY}` e `${FIREBASE_VAPID_KEY}`: sem eles o `envsub` grava vazio e o login no Firebase falha (o app renderiza, mas sem sugestões, ações nem Copibook). Os valores são os das variáveis do GitLab de dev do app (não são segredo de servidor, mas não estão no repo).
2. Dois terminais: `npm run watch` (rspack em watch) e `npm run start:dev` (`dotenv -- run-s config:dev start` → gera `dist/zcli.apps.config.json` e sobe `zcli apps:server dist` na porta 4567). O `task run` do `Taskfile.yml` faz os dois.
3. Abrir um ticket no Zendesk de dev com `?zcli_apps=true` na URL.
4. Token: com `ENV=localhost` o app não assina o JWT; ele lê `localStorage['jwt-token-zendesk']` da origem `http://localhost:4567`. Pegar um JWT válido no console do app instalado em dev (o `app.jsx` loga `>> JWT` vindo de `/debug/api/v2/debug/headers`) e gravar com DevTools → Application → Local Storage → `http://localhost:4567`. Ele vale 1 h (`expiry: 3600`). Assim o app local fala com o BFF de dev (`baseUrl` `https://atendimento-dev.ctbz.com.br`), que fala com o zendesk-agents, o experts-nfs e a AIDA de dev.

## Testar cada ação (dev)

Pré-condições no ticket: CNPJ resolvível (tag `cnpj_zd:<cnpj>`, campo `cnpj` da organização ou tag `cnpj:`), **responsável salvo** (você) e, para sessão ON, a tag `conversationid:` (ticket de WhatsApp). Massa: a empresa de teste do time `12996446000105` é a usada nas coleções Bruno do experts-nfs e do atendimento-zendesk e no cenário do canais-certificado-digital; no exemplo gravado no Bruno do experts-nfs (abr/2026) ela estava `INELEGIVEL` por `CIDADE_INDISPONIVEL` (Curitiba), então conferir a elegibilidade antes de testar emissão. Não há outra massa indicada nos repositórios.

1. **Cabeçalho**: abrir o app e conferir Empresa, Assessor, Carteira e Venc. Procuração e-CAC; em Central de Ações, as bolinhas Nacional/Exterior e o motivo. Para forçar dado novo, limpar o cache da elegibilidade (`DELETE` na mesma rota do experts-nfs, ver [[concierge-experts-nfs]]).
2. **Sessão**: Central de Ações → **Verificar Sessão**. Erro 422 traz a mensagem (sem responsável, sem CNPJ). Depois disso aparece **Nova Ação Manual** (ícone de menu).
3. **Emitir NF**: Nova Ação Manual → Nota Fiscal → Emitir; preencher tomador, valor, impostos; confirmar o checklist. O `execute` só confirma o recebimento; acompanhar o card na fila (Firestore `copilot_actions`) e o comentário interno no ticket. ⚠️ A emissão sai pelo experts-nfs de dev para a plataforma de dev; não conferi até onde ela chega (prefeitura de homologação ou não), então usar só empresa de teste.
4. **Cancelar NF**: Nota Fiscal → Cancelar → escolher a nota da lista (`v3/emissor/cancelamento/:cnpj`) → motivo. Cancelamento em análise na prefeitura aparece como "Cancelamento em análise"; não pedir de novo.
5. **PDF**: Nota Fiscal → PDF Nota Fiscal → filtro de mês → escolher a nota.
6. **Notas recorrentes**: Nota Fiscal → Notas recorrentes (lista, nova recorrência, pausar/retomar/excluir; há horário de corte para cadastrar).
7. **Recálculo de guia**: Impostos → Recalcular guia (lista as guias pela sessão, datas do mês corrente, simulação, confirmar). Sem sessão o BFF devolve 422.
8. **Copibook**: só com liberação no Controle Copilot do supervisor; sem ela a aba diz que não foi liberado.
9. **Lote**: com várias ações `emitir_nota` pendentes, Aprovação Massiva e Cancelamento Massivo.

Certificado digital não se testa pelo app (tópico desligado); ver [[rodar-e-testar-canais-certificado-digital]].

## Testar as rotas sem o app

A coleção do BFF (`docs/bruno/web_v1/zendeskapps/concierge` no atendimento-zendesk) e o passo a passo com JWT estão em [[concierge-atendimento-zendesk]]. Não há coleção Bruno no repo do app nem pasta do concierge no `~/repositories/experts-bruno` (só `aida-back/concierge/add-agent.bru`).

## Deploy

`.gitlab-ci.yml` só inclui o componente `ctbz/devops/recursos/pipeline/ci-cd`; o deploy é `zcli apps:update dist` com `config:<env>` (ver [[subir-secrets-em-apps-zendesk]]). O `task deploy_dev` do `Taskfile.yml` mergeia a branch atual na `develop01` e dá push (ambiente de teste por branch).
