---
name: rodar-testes-e2e-plataforma-crm
description: Como instalar e rodar os E2E (Cypress) do teste-e2e-plataforma-crm localmente em stg/dev03 e como eles rodam na pipeline de outros repositórios (template e2e-plataforma-crm, tags, Currents)
metadata:
  type: reference
tags:
  - teste-e2e-plataforma-crm
  - e2e
  - cypress
repositorio: teste-e2e-plataforma-crm
atualizado_em: 2026-12-08
---

# Rodar os E2E da Plataforma CRM

## Estrutura

- Specs em `cypress/e2e/autoatendimento/*.cy.js` (`chat-history`, `customer-service`, `faq`, `invoice`, `self-service`), comandos em `cypress/support/autoatendimento/{actions,elements,services}.js` e `cypress/support/helpers/*` (iframe, `data-factory` com `generateInvoice` e `closeUserZendeskTickets`).
- Massa: usuários de teste em `cypress/fixtures/data/data-user.json` (`general`, `crm`, `history`, `checkStatus`), dados em `data-crm.json`. Os textos esperados do bot ficam em `cypress/fixtures/messages/{user,system}-*.json` e são comparados **na ordem e por igualdade exata**: qualquer mudança de texto no widget quebra o teste.
- Ambientes: `cypress/environments/stg.config.js` (`https://app-stg.ctbz.com.br`) e `dev03.config.js` (`https://app-dev3.ctbz.com.br`), os dois com o Zendesk sandbox `contabilizei1637606740` e o pagamentos de teste.
- Filtro por tags com `@cypress/grep` (`grepFilterSpecs` e `grepOmitFiltered` ligados): só o que tem a tag pedida roda; um `it` sem tag fica de fora sem aviso.

## Instalar (local)

O binário do Cypress 12.17.4 está versionado em `binaries/cypress/12.17.4/linux-x64/` (~180 MB, deixa o clone lento: o `glab repo clone` pareceu travar, mas só estava baixando).

```sh
cd ~/repositories/teste-e2e-plataforma-crm
CYPRESS_INSTALL_BINARY="$PWD/binaries/cypress/12.17.4/linux-x64/cypress-linux-x64-12.17.4.zip" HUSKY=0 yarn install --frozen-lockfile
npx cypress verify
```

## Rodar (local)

```sh
yarn cypress run --browser chrome --config-file ./cypress/environments/stg.config.js --spec cypress/e2e/autoatendimento/customer-service.cy.js
yarn cypress run --browser chrome --config-file ./cypress/environments/stg.config.js --env grepTags="@regression+@autoatendimento"   # o mesmo conjunto da pipeline
yarn open:stg   # modo interativo
```

- **Precisa da VPN.** Sem ela, `app-stg.ctbz.com.br` responde **403 Forbidden** na borda (página "Error Details" com "Your IP") e o teste falha no login com `Expected to find element: input[id="user"]`.
- `--config retries=0` (nem `--config '{"retries":{"runMode":0}}'`) desliga as retentativas: o `retries.runMode: 4` vem aninhado do `cypress.config.js`; cada falha roda 5 vezes (~45 s de timeout por tentativa). O que funciona é `{ retries: 0 }` no próprio `describe`/`it`, ou `yarn open:stg`.
- Se o 403 mostrar um "Your IP" diferente da saída da VPN (`curl -4 ifconfig.me`), o túnel reconectou ou caiu no meio da execução. Problemas da VPN em [[vpn-forticlient-cookie-deslocado]].
- Mesmo com VPN, o stg às vezes responde **403** no meio da execução (no `cy.visit` ou nas rotas `/api/plataforma/atendimento/...`), principalmente depois de várias tentativas seguidas; o `curl` volta 200 logo depois. Rodar de novo antes de concluir que é bug.
- **Idioma do Zendesk Messaging: rodar sempre em pt-BR.** O messenger segue o idioma do Chrome, que no Linux vem das variáveis `LANG`/`LANGUAGE` do ambiente (a flag `--lang=pt-BR` e `intl.accept_languages` no `before:browser:launch` **não** mudam nada). A imagem da pipeline (`Dockerfile`) define `LANG=pt_BR.utf8` e `LANGUAGE=pt_BR:pt`, então lá ele abre em português (`Janela de mensagens`, `Fechar`, `Digite uma mensagem`); numa máquina com `LANG=en_US.UTF-8` ele abre em inglês (`Messaging window`, `Close`). Os seletores do repo ficam **só em pt-BR** (decisão de 27/11/2026, MR !5), então localmente é preciso subir o Cypress em pt-BR:
  ```sh
  LANGUAGE=pt_BR:pt LANG=pt_BR.UTF-8 yarn cypress run --browser chrome --config-file ./cypress/environments/stg.config.js --spec cypress/e2e/autoatendimento/customer-service.cy.js
  LANGUAGE=pt_BR:pt LANG=pt_BR.UTF-8 yarn open:stg
  ```
  Funciona mesmo sem o locale pt_BR gerado no sistema (`locale -a`), porque o Chrome traz as próprias traduções. Histórico: o !4 deixou só o inglês (passava local, em inglês) e quebrou o job `e2e-plataforma-crm-feat-autoatendimento` do master (job 18441350894); o !5 trocou para pt-BR.
- Rodar as 5 specs de `@regression+@autoatendimento` juntas localmente derrubou o Cypress ao passar para a 2ª spec com `Error: * is not a valid URL` (erro interno do runner, 27/11/2026); a mesma spec sozinha (`--spec`) passou. Se acontecer, rodar spec a spec.
- Para investigar um seletor que sumiu, criar uma spec temporária (ex: `zz-debug.cy.js`, com `{ retries: 0 }`) que repete os passos e grava com `cy.writeFile` os `iframe`/`button` do `contentDocument` em `cypress/downloads/`; apagar depois. Rodar uma spec apaga `cypress/downloads/example.txt` (versionado): restaurar com `git checkout -- cypress/downloads/example.txt`.
- Os temas/subtemas do widget em stg vêm do banco `atendimento-zendesk` de dev (`bots_temas`, `id_tema_antecessor` = tema pai, `ativo`); consultar lá (serviço `dev_crm_atendimento_zendesk`, proxy `sql_crm_dev`) quando o fluxo do widget não bater com as fixtures.
- Commits: o hook do repo (commitlint) exige primeira linha com no máximo 80 caracteres e tipos `fix`, `docs`, `refactor`, `test`, `build`.
- Relatórios e screenshots em `cypress/reports/` (`yarn report:create:linux` monta o HTML).

- **Armadilha: a tela de ouvidoria quebra os testes do usuário `crm`.** Depois de "Contabilidade", o widget chama `atendimento/faleconosco/elegivel-auditoria/verificar` (BFF → `atendimento-zendesk` `GET bots/core/verificar-cliente-elegivel-ouvidoria/:cnpj`). Se devolver `true`, mostra antes a tela "Como posso ajudar você hoje?" com **Atendimento** / **Reclamação/Elogio** (`OmbudsmanValidationGuard` → `OmbudsmanFlowOptions`, botões `attendance-button`/`complaint-button`). O cliente é elegível se o CNPJ estiver em `clientes_habilitados_ouvidoria` **ou** se tiver ticket com `updated_at` nas últimas 24h no banco `atendimento-zendesk` (qualquer atualização conta, até de automação do Zendesk). O usuário `checkStatus` (13675869000188) está na tabela, então o teste dele sempre clica em "Atendimento" (`chooseServiceAfterAccounting`). O usuário `crm` (`nao.alterar.autoatendimento@...`, 24029490000117) **não** está, e as specs dele vão direto para "Quero falar sobre um novo assunto": quando algum ticket dele é atualizado, ele fica elegível por 24h e `self-service` (4 testes, `actions.js:63`) e `customer-service` (`chamadosEmAberto` nunca chamado) falham em todos os repos que rodam o job. Aconteceu em 08/12/2026: a automação "Urgente por tempo | +24hrs comerciais" do sandbox atualizou o ticket-âncora #25792 às 15:01 UTC. Correção no MR !6 (`fix/e2e-ouvidoria-autoatendimento`), depois da revisão do Petherson (teste sem `if`): em 09/12/2026 o CNPJ do `crm` foi incluído em `clientes_habilitados_ouvidoria` do banco `atendimento-zendesk` de **dev**, que é o que o stg usa (o `checkStatus` já estava lá), e as specs do `crm` chamam sempre `chooseAttendance`/`chooseAttendanceIframe` depois de "Contabilidade". O clique não vira mensagem do chat, então os fixtures não mudam. A rota `POST atendimento/zendesk/clientes-habilitados-ouvidoria/cadastro-massivo` **substitui a lista inteira** (`deleteMany` + `createMany`): se alguém chamá-la sem esses CNPJs, os testes voltam a quebrar. A elegibilidade fica 3 min em cache. No mesmo MR, o "Deve finalizar um atendimento via chat do Fale Conosco" (`customer-service`) perdeu o `@regression` (liberado pela Juliane e pelo Petherson), porque mesmo passando pela ouvidoria ele falha mais adiante em stg, no `cy.wait('@dadosEmpresa')`.
- O botão "Quero falar sobre um novo assunto" só aparece se `atendimentos-em-aberto` devolver ticket aberto, por isso o usuário `crm` mantém um ticket-âncora aberto de propósito ("Ticket Teste Nao Fechar", #25792, de 03/12/2026). Os tickets que o E2E cria são fechados logo depois. Para conferir: GET em `/api/v2/search.json?query=type:ticket requester:<email> status<solved` no sandbox (credencial em `~/repositories/experts-bruno/zendesk-api`), ou a tabela `tickets` do banco `atendimento-zendesk` de dev (serviço `dev_crm_atendimento_zendesk`).
- Para diagnosticar a tela em que o widget parou: spec temporária com `{ retries: 0 }` que faz login à mão, clica em "Contabilidade", espera e grava com `cy.writeFile` os `button` (`data-testid` + texto), o `innerText` do `#root` e as respostas das rotas `/api/plataforma/atendimento/...` capturadas com `cy.intercept`. Localmente (Chrome 158) o `cy.login` do repo falhou em `div[class="menu"]` mesmo com a home carregada; o login feito à mão funcionou.
- Os artefatos (screenshots) do job E2E dão 403 pela API para quem não é do projeto, e o Currents pede permissão na organização: para ver a tela da falha, reproduzir localmente.

## Na pipeline

- Template `~/repositories/pipeline/templates/e2e-plataforma-crm/template.yml`, job `e2e-plataforma-crm-feat-autoatendimento`, stage `post-staging`, imagem `teste-e2e-plataforma-crm:latest` (gerada pela pipeline deste repo, com `yarn install` no build). Roda `yarn run:cloud:stg` com `CYPRESS_grepTags: "@regression+@autoatendimento"`, ou seja, **só os `it` com `@regression`** (o `@autoatendimento` vem do `describe`).
- Habilitado por `E2E_ENABLED`, `E2E_PLATAFORMA_CRM` e `E2E_PLATAFORMA_CRM_FEAT_AUTOATENDIMENTO` no `pipeline/custom/...` do repo que faz deploy (ex.: `plataforma-web`, `contabilizei-front`; o `contabilizei-pagamentos` desliga). O próprio `contabilizei-crm-widget-window` não roda esse job.
- As execuções vão para o Currents (projeto `DXFHsV`); o link "Run URL" aparece no log do job. Para ver o último resultado sem Currents: `glab api "projects/ctbz%2Fengajamento-experiencia%2Farquitetura%2Fplataforma-web/jobs?per_page=100"`, filtrar `name == e2e-plataforma-crm-feat-autoatendimento` e ler o `trace`.
- Em 26/11/2026 (job 18408389282 do `plataforma-web`) os 7 testes com `@regression` passaram; `customer-service.cy.js` e `faq.cy.js` rodaram com 0 testes. Em 18/11 o "Deve gerar um novo atendimento (ticket)" falhou nas 5 tentativas (a 1ª mensagem do bot veio fora de ordem) e passou depois: é intermitente.

Métrica e cobertura do squad Canais: [[e2e-criticos-canais]].
