---
name: endpoints-autenticacao-bot
description: "Endpoints que o bot WhatsApp Experts (Ultimate) usa para identificar o cliente: empresa por telefone/CNPJ (plataforma-crm-web via consulta CNPJ: plano, jiraStatus, jiraFinalizado, abertura, assessor/emailAssessorOngoing) e processos de abertura por telefone (atendimento-zendesk → Abertura); como chamar e o que cada um devolve"
metadata:
  type: reference
tags:
  - ultimate
  - autenticacao
  - atendimento-zendesk
  - plataforma-crm-web
---

# Endpoints de autenticação/identificação do bot

Conferido em 2026-11-16 (código e dashboard). Todos passam pelo API gateway (Kong) do atendimento; as credenciais (url e `x-api-key`) vêm da cloud function `zendeskbot-config` e ficam em cache na skill `find-companies-by-phone` (`scripts/bots_api.py`: `credentials('prd')`, `gateway_headers`).

## Empresa (cliente já com CNPJ)

| Integração na Ultimate | Rota | O que devolve |
| --- | --- | --- |
| `[pltf-crm] POST \| count CNPJs (only count) - Shared` | `…/plataforma/atendimento/v2/bots/whatsapp/dados-cliente/buscar-por-telefone` (`plataforma-crm-web`) | empresas do telefone (ativas/rascunho, inativas, qualquer status; BP x Experts). Skill `find-companies-by-phone` |
| `[pltf-crm] GET \| consulta CNPJ - Shared` (`673b8c73da41e7fc95e7a4bf`, no reply `Wpp Shared \| Id Empresa Auth v02`) | `POST …/dados-cliente/buscar-por-telefone-e-cnpj` (`BuscarDadosGeralWhatsAppBotFacade`) | `empresaLogada`: `categoriaPlano`, `jiraStatus` → `statusJira`, `jiraFinalizado`, `abertura` → `aberturaEmpresa`, `assessor` → **`emailAssessorOngoing`** ([[validar-email-tomador-nfs]]), regime, município etc. |
| autenticação básico/padrão | `…/fluxo/interacao/api/v1/bots/whatsapp/autenticacao/basico-padrao` (`atendimento-zendesk`) | statusBot, fluxos por área. Skill `find-company-whatsapp-auth`; sem CNPJ responde 500 |

- `jiraStatus` só vem quando a empresa tem `idProcesso` e `identificarEmpresaAbertura()` é verdadeiro; vem da Abertura com cache de 3 h por `idProcesso` (`AberturaFacade.consultarProcessoPorId`).

## Processo de abertura (sem empresa ativa)

Base: `/atendimento/zendesk/bots/whatsapp/fluxo/interacao/api/v1/bots/whatsapp/identificacao/processos` (`atendimento-zendesk`, **GET**). Bruno: `experts-bruno/ultimate-ai-bots/bots/wpp-main/id_abertura/`.

- `GET /contagem/{+55telefone}` → Abertura `integracao/twilio/processo/telefone/{tel}` (empresas da Abertura cujo **sócio** tem o telefone). Descarta status `FINALIZADO`; separa `experts` x `basicoPadraoMultibeneficios` pelo plano do processo; o bot usa o primeiro de `listasIDs.total` (`primeiroIdProcessoListTotal`, `idProcessoExperts`, `totalProcessosAberturaListTotal`).
- `GET /dados/{idProcesso}/telefone/{+55telefone}` → Abertura `integracao/twilio/{id}/processo`: `statusJira` (= `ProcessoAbertura.status`), `plano`, `idJira`, empresa, assessor. Não confere se o telefone é do processo.
- Sem cache no `atendimento-zendesk`. Detalhes da cadeia e do sync com o Jira: [[roteamento-n1-ativacao-soci]].

## Config

- `[zd-fns] GET | config env - Shared` (`668c345bc2932ebcec62a717`): carrega a config do bot e calcula os rollouts da IA de Ativação ([[rollout-ia-ativacao]]).

## Consulta CNPJ com empresa inativa (`GET …/dados-cliente/experts/cnpj/{cnpj}`)

Conferido em 2026-12-15 no código da plataforma-crm-web (`BuscarDadosClienteWhatsappExpertsPorCnpjFacade` → `BuscarDadosGeralWhatsAppBotFacade.prepararDadosParaRetorno`; clone local em `c74717cd`, o fetch do Bitbucket falhou) e em prd com os CNPJs de teste de [[clientes-inativos-cnpjs-teste]]. Empresa inativa volta **200** (não 404), com:

- `empresaInativa: true`, `empresaLogada.status: "INATIVO"`, `empresaLogada.motivoStatus`: `INADIMPLENCIA`, `CANCELAMENTO` ou `BAIXA` (enum `motivoStatus` da empresa).
- `possuiAcessoBasicoPadraoMultibeneficios: false` (exige status `ATIVO`/`RASCUNHO`), mesmo para plano AVANCADO: é o flag que leva à mensagem "plano sem WhatsApp" quando o bot não desvia antes para inativos ([[inativo-tel-internacional-plano-sem-whatsapp]]).
- `possuiTelefoneVinculadoEmpresa: true` **sempre** nessa rota (fixo no `prepararDadosParaRetorno`, não confere telefone).
- `possuiAcessoBank` só olha se há telefone principal (vem `true` em inativa); `possuiAcessoExperts` só olha se o plano contém `EXPERT`.
- CNPJ inexistente: 404 com a mensagem `empresa <cnpj> nao encontrada`.

### Trazer `motivoStatus` para o bot (avaliado em 2026-12-15, PRD-182915)

- **Na API não precisa mudar nada**: a rota já devolve `data.empresaLogada.motivoStatus` (`null` em empresa ativa sem histórico; `INADIMPLENCIA`, `CANCELAMENTO`, `BAIXA` nas inativas), conferido em prd.
- O que falta é o mapeamento na integração da Ultimate `[pltf-crm] GET | consulta CNPJ - Shared` (`673b8c73da41e7fc95e7a4bf`): ela mapeia `empresaInativa`, `categoriaPlano`, `CNPJ` etc., mas não `motivoStatus`. Basta incluir `empresaLogada.motivoStatus` → `motivoStatus`, no mesmo formato do `categoriaPlano`.
- Impacto: a integração é usada pelo Id Empresa Auth (todas as versões, inclusive a de prd) e pelo CSAT, e a mudança vale na hora para todos, sem ponteiro. Só o Cliente Inativo lê `motivoStatus`, e a v05 sempre o sobrescreve (`count CNPJs inativos`/`autentica CNPJ`), então só a v06 (atalho com `CNPJ`) passa a usar o valor da consulta.
- Empresa ativa com motivo (BigQuery `saude_empresa.empresa`, período 202611): 7.481 ativas com `RETORNO` (o menu de inativos não reconhece → OTP, igual a hoje) e só 3 com motivo de inativa antigo (2 `INADIMPLENCIA`, 1 `CANCELAMENTO`). Esses 3, se forem Básico sem Jira, cairiam no menu de inativos pelo atalho da v06.
- **Feito em 2026-12-15** (Glener): cenário `Success` da integração com `motivoStatus` ← `data.data.empresaLogada.motivoStatus` (as queries da Ultimate começam em `data.` + o `data` da resposta, ex: `data.data.empresaInativa`).
