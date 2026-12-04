---
name: avisos-mensagens-alcance-x-exibicao
description: Avisos e mensagens (zendeskapp-warnings-and-messages) - a exibição no ticket e a contagem de alcance usam o mesmo motor de regras, mas sobre bases diferentes; por isso cidade, processo, ramo etc. ficam "fora da base" só na contagem.
metadata:
  type: reference
tags: [atendimento-zendesk, zendeskapp-warnings-and-messages, avisos-e-mensagens]
---

# Alcance x exibição das regras de avisos e mensagens

Um motor só (`src/domain/zendeskapps/warnings-and-messages/regras/motor.ts`: E entre condições, OU entre regras), aplicado em dois momentos com fontes diferentes:

- **Exibição (ticket aberto)**: `consulta/mapear-contexto-cliente.ts` monta o contexto do cliente do ticket na hora, pela plataforma-crm-web (`dados-cliente-atendimento`). A cidade vem de `codMuncipioIbge` (7 dígitos; a UF sai dos 2 primeiros). Ou seja, na exibição o dado de cidade existe e a regra é aplicada de verdade.
- **Alcance (contagem na tela de cadastro)**: `alcance/alcance.service.ts` roda o mesmo motor sobre `bases.clientes()`, cópia do painel-assessor (`cliente_resumo` + `dim_cnae_cliente`, diária do BigQuery, só empresas ATIVA, recarregada a cada 10 min). Essa base não tem processo, planilha_processo, ramo_atividade, cidade nem certificadora (`CRITERIOS_FORA_DA_BASE`), e `status_empresa` diferente de ATIVA também fica fora. Esses critérios voltam em `criteriosForaDaBase` e o front mostra o aviso de contagem parcial e não aplica a RN14 (mínimo de 1 destinatário).

## Armadilha: "o número é o mínimo" só vale para o operador "é"

No motor, dado ausente "não é nenhum dos valores": com `op: is` a condição dá falso (a regra conta 0, e o total, somado por OU, é um piso); com `op: is_not` ("Cidade não é X") a condição dá verdadeiro para todo cliente da base, e a regra conta como se a cidade não existisse, o que pode dar mais que o real (teto, não piso). O texto do front ("o número mostrado é o mínimo") fica errado nesse caso. Levantado em 2026-12-02, ao validar os ajustes do app.

## De onde saiu a escolha do painel-assessor

O épico PRD-164638 não define a fonte do alcance: pede só um motor único no servidor e um endpoint rápido o bastante para o debounce, e deixa em "Pontos em aberto" a fonte oficial de cada dado do cliente (inclusive cidade) e o atraso dela. A base do painel-assessor foi escolha de implementação, durante a sessão com o Claude em 27/11/2026 (ver [[fontes-dados-cliente]], seção "Base do alcance já existe no painel-assessor"), e não aparece entre os itens marcados como decididos pelo usuário no [[plano-api-avisos]]. Vale validar com o PM/PO. Detalhe: a `cliente_resumo` tem a cidade **por nome** (sem código IBGE). Cidade ficou fora da contagem por causa desse formato, não por falta do dado; dá para casar nome + UF com a tabela oficial de cidades que já está embutida no repo.

## Viabilidade de contar com as mesmas fontes da consulta (02/12/2026)

Chamar o crm-web por CNPJ no `/alcance` não é viável (~178 mil clientes ativos por cálculo, com debounce de 300 ms). O caminho viável é trazer o mesmo dado em lote: `dw_contabilizeiapp.Empresa` no BigQuery (ver [[fontes-dados-cliente]]) cobre cidade por IBGE, ramo, status além de ATIVA e natureza/abertura no mesmo formato do crm-web, por um manifest do painel-sync. Certificadora e processo/planilha de processo não têm base em lote e seguiriam fora (com o aviso).

## Levar cidade, ramo, natureza e abertura para o alcance: onde mexer (02/12/2026)

- **Só o atendimento-zendesk precisa mudar de verdade.** O banco do painel-assessor é migrado por este mesmo repositório (`painel-assessor/migrations`), o painel-sync já lê `contabilizei-dataflow.dw_contabilizeiapp.Empresa` (`origens-diretas-sql.manifest.ts`, para o `fato_faturamento_mensal`), então a service account já tem acesso e não há mudança de IAM nem de dbt.
- **O aviso do front sai sozinho.** O `zendeskapp-warnings-and-messages` monta o aviso de contagem parcial e a dispensa da RN14 a partir de `criteriosForaDaBase` da API (`avisoForaDaBase`, `regraForaDaBase`, `totalParaRn14` em `src/features/mensagens/regras.ts`); não há lista fixa de critérios no fluxo real. No front só ficam ajustes cosméticos: o comentário de `regras.ts` que lista os critérios e o `CRITERIOS_FORA_DA_BASE` do mock `src/dev/fake-api.ts`.
- Natureza jurídica e tipo de contrato (abertura x migração) **já estão na base** (`cliente_resumo.natureza_juridica` e `tipo_cadastro`) e nunca entraram em `CRITERIOS_FORA_DA_BASE`, ou seja, não geram aviso hoje. Trazê-los da `Empresa` serve para ter o mesmo formato da consulta por ticket, não para tirar aviso.
- Formato na `Empresa` (ATIVO, 178.088 linhas, 100% preenchidas): `enderecoEmpresa_codIbge` com 7 dígitos (o `enderecoEmpresa_municipio` é um id do Datastore, não o nome), `ramosAtividade` como array de `{value: COMERCIO|SERVICO}`, `naturezaJuridica` como enum da plataforma (`EMPRESA_LTDA`, `EMPRESARIO_INDIVIDUAL`, já tratado por `naturezaDoCliente` via `NATUREZA_DA_PLATAFORMA`) e `abertura` booleano.
- **Implementado em 02/12/2026** (drafts): atendimento-zendesk !283 (tabela `dim_empresa_plataforma` + manifest diário, 1/2) e !284 (alcance lendo a tabela; `CRITERIOS_FORA_DA_BASE` fica com processo, planilha_processo e certificadora, 2/2, sai do !283); front zendeskapp-warnings-and-messages !27 (só comentário, mock e spec). Ordem de deploy: migration e primeira carga do !283 antes do !284, senão a carga da base falha e o alcance dá 502.

## Custo de CPU de cada `POST /alcance` (medido em 03/12/2026)

- A carga da base fica em cache por 10 min **por instância** (`bases.service.ts`). Cada requisição roda o motor sobre a base inteira em memória: um `filter` por regra (`porRegra`) e mais um para o `total`, ou seja, (N+1) varreduras. Cada condição normaliza de novo os valores de cada cliente (`map`/`normalizar`/`filter`). Tudo é síncrono e bloqueia o event loop do pod durante o cálculo, e o front dispara a cada mudança (debounce de 300 ms).
- Benchmark local do `motor.ts` do master (base sintética, notebook, mediana de 5 execuções): com 3 regras simples, 98 ms para 178 mil clientes e 180 ms para 307 mil (ativas + inativas). Com 10 regras de 20 mil CNPJs cada, 545 ms e 960 ms. Heap dos contextos: ~81 MB e ~114 MB.
- Otimizações baratas: avaliar cada cliente uma vez só por regra e tirar o `porRegra` e o `total` da mesma passada; normalizar os valores do cliente na carga, não a cada requisição. Contexto: feature "empresas inativas no alcance" (opção 2, `dim_empresa_inativa`).

## Inativas no alcance (`dim_empresa_inativa`, 03/12/2026)

Implementado em atendimento-zendesk!289 (opção 2 do plano), com a flag em k8s-configmap!471 e o mock do front em zendeskapp-warnings-and-messages!29 (os três em draft):

- `dim_empresa_inativa` (painel-sync, grupo diário): CNPJs `INATIVO` da `dw_contabilizeiapp.Empresa` com a mesma escolha de linha da `dim_empresa_plataforma`. Ela fica **fora** do escopo de todos os ativos, numa lista própria (`MANIFESTOS_DIARIO_INATIVAS`), porque um teste exige o escopo em toda a `MANIFESTOS_FASE_2`. A flag é `APP_MODULES_PAINEL_SYNC_DIM_EMPRESA_INATIVA`.
- A base do alcance faz `UNION ALL` das inativas que a `cliente_resumo` não tem, com `statusEmpresa: 'INATIVA'`.
- `criteriosForaDaBase`:
  - `status_empresa` só para Em ativação, Em migração e Migrada;
  - `plano`, `cnae` e `certificadora` em toda regra que deixa as inativas passar: sem condição de status ou admitindo Inativa (as inativas não têm esses dados). Com a flag ligada, quase toda mensagem com plano ou CNAE mostra contagem parcial (review do MR).
- Regras **sem** status passam a contar as inativas nos critérios que elas têm. Isso também vale para a lista ordenada por Destinatários, as quantidades por valor e a checagem da planilha de CNPJ, que usam a mesma base.
- O front não tem indicativo fixo de Inativa: o badge "contagem parcial" e o aviso vêm de `criteriosForaDaBase`.
- Armadilha na worktree: o `node_modules` copiado veio do pnpm 8, e o pnpm 11 global aborta sem TTY. Use `CI=true npx -y pnpm@9.15.9 install --frozen-lockfile` (versão do Dockerfile) e `npx prisma generate --generator client`. Specs fora do módulo quebram pelo `.env` local (tópicos com o projeto GCP pessoal), sem relação com a mudança.
- Flag de leitura (review do Bruno): `APP_MODULES_WARNINGS_AND_MESSAGES_ALCANCE_INATIVAS` no ConfigMap do `atendimento-zendesk` (o app do `POST /alcance`), separada da flag de carga do painel-sync. Sem ela, a única forma de desligar as inativas era `TRUNCATE dim_empresa_inativa` em prd. A variável é lida na subida do pod.
- Memória do pod do `/alcance`, medida em dev em 03/12/2026 (review do Bruno). O app é o deployment `atendimento-zendesk-dev` (limite 2048M, request 1024M) no `crm-dev`; o deployment `atendimento-zendesk` do mesmo namespace é um resto travado em `Init` (secret inexistente) e o limite de 512Mi dele não vale. Em prd, `atendimento-zendesk-prd`: limite 2 GiB, uso de ~190 a ~520 MiB por pod.
  - Só ativas (176 mil): cgroup de 239 → 446 MiB na primeira carga (pico de 459).
  - Com as 131 mil inativas: 202 → 529 MiB na primeira carga (pico de 531); na recarga do cache (10 min), o pico ficou em 532 e assentou em ~373 MiB. A primeira chamada leva de 17 a 19 s nos dois casos.
  - Como medir: `memory.current`/`memory.peak` do cgroup por `kubectl exec` (o `kubectl top` atrasa) e chamada direta ao pod por port-forward na 8080: a API não confere a assinatura do JWT (só o Kong confere), basta `sub` = `x-zendesk-user-id` de um membro do grupo Publicador. Os segredos resolvidos pelo `secrets-init` só aparecem no `/proc/<pid do node>/environ`, não no `env` do `kubectl exec`.
  - As migrations do `painel_assessor` não estão na imagem nem no CI: rodar o `painel-assessor/migrar.mjs` copiado para o pod (`kubectl cp`) com a `DATABASE_URL_PAINEL_ASSESSOR` do processo. A `criar-dim-empresa-inativa` foi aplicada em dev assim em 03/12/2026, e a carga trouxe 131.163 linhas.