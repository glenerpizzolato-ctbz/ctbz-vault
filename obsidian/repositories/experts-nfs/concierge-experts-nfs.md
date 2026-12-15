---
name: concierge-experts-nfs
description: "O que o experts-nfs faz pelo concierge (Zendesk app e copilot): elegibilidade v3 com cache Redis de 1 h e DELETE que invalida, regra (cidade, status, certificado; não olha plano nem procuração), de onde vem a procuração e-CAC, rotas de NF usadas pelo app via proxy do BFF, emissão/cancelamento pelo zendesk-agents, onde roda e como testar (vitest, Bruno, massa)"
metadata:
  type: reference
tags:
  - experts-nfs
  - concierge
  - nota-fiscal
repositorio: experts-nfs
criado_em: 2026-12-14
retrato: "experts-nfs master 4663a20b"
---

# experts-nfs pelo concierge

Serviço Fastify (awilix, Prisma, Redis) de nota fiscal dos Experts. Para o concierge ele é a fonte de **elegibilidade** do cabeçalho do [[visao-geral-zendeskapp-concierge|app]] e de todos os dados de NF dos formulários, e o executor da emissão/cancelamento que o zendesk-agents dispara depois que o assessor aprova a ação. Ecossistema em [[ecossistema-concierge]].

## Como o concierge chega aqui

- **App → BFF → experts-nfs**: o app chama `…/zendeskapps/concierge/actions/experts-nfs/<caminho>` e o BFF repassa qualquer verbo e caminho para o Cloud Run com ID token do Google (proxy `@All('experts-nfs/*')`, ver [[concierge-atendimento-zendesk]]). Não há rota específica de elegibilidade no BFF.
- **zendesk-agents → experts-nfs**: execução das ações `emitir_nota` e `cancelar_nota` (`POST /v3/emissor/emitir`, `POST /v3/emissor/cancelar-nota`, por `src/infra/clients/experts-nfs.client.ts` do zendesk-agents, conferido num clone de 2026-09). O desfecho volta pelo `callback` e vira comentário interno no ticket.
- O BFF também usa `GET /v3/emissor/atividades/jornada-tributaria/:cnpj` e `…/cindop/:cod/:nbs` por rotas próprias (`jornada-tributaria-completa`, `cindop`).

## Elegibilidade v3

- Rotas: `GET /v3/empresa/:cnpj/elegibilidade` e `DELETE /v3/empresa/:cnpj/elegibilidade` (`src/modules/v3/empresa/routers/empresa.router.ts`).
- Controller (`controllers/empresa.controller.ts`): CNPJ precisa casar `/^[A-Z0-9]{14}$/i` (já pronto para o alfanumérico; senão 400). Cache Redis (`@contabilizei-private/simple-cache`, `getOrCache`) na chave `empresa-elegibilidade:<CNPJ em maiúsculas>` por **1 h** (`TimeInSeconds.A_HOUR`). O `DELETE` faz `cache.del` na mesma chave e responde 200 sempre (idempotente); serve para refletir dado novo (ex: certificado recém-emitido).
- Resposta: `{statusCode: 200, message, data: {status: 'ELEGIVEL'|'INELEGIVEL', motivo?, data: <dados da empresa>, hasEmissorExterior?}}`. Inelegível também é 200; 400 (CNPJ), 404 (empresa não encontrada) e 502 `EXTERNAL_API_ERROR` (back-worker falhou) são os erros.
- Regra (`services/elegibilidade.service.ts`), primeiro motivo que bater:
  1. `CIDADE_INDISPONIVEL`: cidade/regime fora da configuração v3 (`cidadeRegimeConfigService.getRegimeComCidade(codIbge, regime)` → `!isElegivelV3`) ou cidade desativada (`cidade.disabled`), mesmo motivo nos dois casos.
  2. `INATIVO`: `status !== 'ATIVO'`.
  3. `CERTIFICADO_INDISPONIVEL`: sem `validadeCertificadoDigital`.
  4. `CERTIFICADO_VENCIDO`: validade no passado.
- **Não olha plano nem procuração e-CAC.** `PLANO_INVALIDO` existe em `src/modules/internal/emissor/enum/motivos-inelegivel.ts`, mas a v3 não usa.
- `hasEmissorExterior` vem da configuração da cidade e só aparece quando a cidade está cadastrada (o app trata a ausência como "exterior não disponível").
- Dados da empresa: `empresaFacade.getDadosEmpresa` → back-worker (plataforma) `GET /rest/auth/experts/dados-empresa/:cnpj`, com 2 retentativas. O DTO tipado (`src/modules/common/contabilizei/empresa/dto/dados-empresa.ts`) tem `plano`, `validadeProcuracaoEcac`, endereço etc., mas **não** `possuiProcuracaoEcac`: o facade devolve o JSON cru, então o que o app lê como procuração é o que o back-worker manda, sem regra aqui.

## Onde o plano aparece

`src/modules/v3/emissor/services/empresa-validation.service.ts` (`isExperts` = `plano.toUpperCase().includes('EXPERT')`; na falha da consulta assume Experts) decide **só se abre card no Jira NFEXP** quando a nota não sai: `callback.usecase.ts` (nota não emitida), `jira-nota.usecase.ts` (inelegível ou retroativa) e `copilot-massivo-ack.usecase.ts`. Não bloqueia emissão. Ver [[planos-e-funcionalidades]].

## Rotas usadas pelo app (via proxy)

| Tela | Rota |
| --- | --- |
| Cabeçalho | `GET /v3/empresa/:cnpj/elegibilidade` |
| Emitir | `GET /v3/tomador/:cnpjEmissor`, `POST /v3/emissor/atividades/resumo-impostos`, `GET /v3/emissor/atividades/codigo-municipal/local-prestacao`, `GET /v3/emissor/lookup/{address/:cep,currency-quotation/:moeda/:date,paises,moedas}` |
| Cancelar | `GET /v3/emissor/cancelamento/:cnpj` (notas canceláveis e as em análise) |
| PDF | `GET /v3/notas-fiscais/plataforma/:cnpj?start_month…` e `/:cnpj/:id` |
| Recorrentes | `POST /v1/notas-recorrentes/:cnpj` e `POST /v1/notas-recorrentes/notas-disponiveis/:cnpj?limit&offset` (leituras via POST com corpo `{searchKey:''}`) |

A validação completa da emissão fica no `/v3/emissor/emitir` (`emissao-validation.service.ts`: elegibilidade, tomador, CEP, IM, impostos, exterior). `POST /v3/warmup/:cnpj` aquece jornada tributária (nacional e exportação), notas dos últimos 90 dias e tomadores; quem chama não foi conferido.

## Onde roda

Cloud Run `experts-nfs` em `contabilizei-experts-dev` (`https://experts-nfs-uzyfdfmsca-uc.a.run.app`, também `https://experts-nfs-416872398669.us-central1.run.app`) e `contabilizei-experts-prd` (`…-gky3vljvwq-uc.a.run.app`). O BFF monta a URL com `GCP_EXPERTS_CLOUD_RUN_ID`. Também atrás do Kong Experts (`https://experts.contabilizei-dev.com.br/api/nfs` em dev).

## Testar

- Instalar: ver [[build-e-validacao-local]] (deps privadas). Neste snapshot: `CI=true NPM_CONFIG_USERCONFIG=<npmrc temporário com token> npx -y pnpm@10.12.4 install --frozen-lockfile`.
- `npx vitest --run` (o script `test` roda `prisma generate` antes) → **211 arquivos, 3125 testes passaram** (2026-12-14). `npx tsc --noEmit` (`typecheck`) → ok.
- Só o módulo: `npx vitest --run --coverage.enabled=false src/modules/v3/empresa` → 7 arquivos, 78 testes ok. Sem desligar a cobertura o comando sai com código 1 mesmo com tudo verde, porque o limite global de 95% vale para a rodada parcial.
- Local: `pnpm dev` (`tsx watch --env-file=.env`; `.env` do passbolt, ver README) e `docker-compose` para dependências.
- Bruno (`docs/bruno`): `v3/empresa/get-elegibilidade.bru` (documenta cache e motivos), `v3/empresa/warmup.bru`, `v3/emissor/{emitir,cancelar-nota,cancelamento-listar,cancelamento-solicitar}.bru`. Ambientes `local`, `dev (Cloud Run)` (identity token em `gcp_jwt`), `dev (Kong Experts)` (`kong_token`), `prd (…)`. Não há `.bru` para o `DELETE` da elegibilidade: é o mesmo request com método DELETE.
- Massa: `12996446000105` (empresa de teste do time, `EXPERT_ESSENCIAL`, Curitiba); no exemplo salvo no Bruno ela vinha `INELEGIVEL` por `CIDADE_INDISPONIVEL`. Para ver o cabeçalho mudar depois de alterar dado na plataforma, dar `DELETE` na elegibilidade e reabrir o app.
- Prd: só `GET` de leitura; nunca `emitir`/`cancelar-nota`/`DELETE` em empresa real.

## Relacionadas

[[visao-geral-zendeskapp-concierge]] · [[concierge-atendimento-zendesk]] · [[dependencias-experts-nfs]] · [[ecossistema-concierge]] · [[planos-e-funcionalidades]]
