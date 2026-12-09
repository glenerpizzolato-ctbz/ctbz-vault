---
name: fontes-dados-cliente
description: "De onde o atendimento-zendesk tira cada dado do cliente (plano, status, regime, ramo, município/UF, CNAE, natureza jurídica, tipo de contrato, certificadora, processo de abertura, grupos do guardião): clients prontos (crm-web, plataforma, Zendesk) para 1 cliente e BigQuery para a base inteira, com as lacunas"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - avisos-e-mensagens
  - dados-cliente
repositorio: atendimento-zendesk
---

# Fontes de dados do cliente no atendimento-zendesk

Levantado em 27/11/2026 para o motor de regras de avisos e mensagens ([[PRD-179459]], artefato [[plano-api-avisos]]), sobre o `master` @ `e20a15a20`. Serve para qualquer funcionalidade que precise de atributos do cliente.

## Um cliente (dados atuais, por API)

| Dado | Fonte | Client em `src/infra/clients/` |
|---|---|---|
| Plano, status (ATIVO/INATIVO), regime, ramos (COMERCIO/SERVICO), `codMunicipioIbge`, razão social | crm-web `GET /auth/atendimento/v2/bots/whatsapp/dados-cliente/basico-padrao?cnpj=&telefone=` | `plataforma-crm-web/dados-cliente-basico-padrao` |
| Os mesmos dados para Experts (mais `abertura`, `assessor`, `vencimentoCertificado`) | crm-web `.../dados-cliente/experts` | `plataforma-crm-web/dados-clientes-experts` |
| Processo de abertura pelo telefone (reserva; o principal são as tags, abaixo), com `id` e `abertura` | crm-web `GET /auth/atendimento/processo/telefone?telefone=` | `plataforma-crm-web/dados-cliente-abertura` |
| Certificadora. **Armadilha:** o crm-web (`BuscarEmissorCertificadoClienteFacade`) repassa o serviço `contabilizei-certificados` (`certificate.base_url` + `/v2/backoffice/{cnpj}`, prod `https://certificado.contabilizei.com/certificado/api`) e devolve `SOLUTI` quando a certificadora vem nula, então "sem certificado" aparece como Soluti | crm-web `GET /auth/atendimento/v2/bots/core/dados-cliente/certificado/emissor?cnpj=` | `plataforma-crm-web/buscar-dados-integracoes` |
| Empresa completa (endereço, plano `categoriaV2`, regime, status) e o `id` interno | plataforma (contabilizeiapp) `GET /empresa/auth/getByCnpj` | `plataforma-notas-worker/empresas` |
| CNAEs da empresa | plataforma `GET /nfse/rest/cnae-empresa/listar/{idEmpresa}` | `plataforma-notas-worker/cnaes` |
| Dados completos em tempo real (lê o cadastro da empresa no Datastore): plano, status, regime, `ramoAtividade`, `codMuncipioIbge`, `cidade`, **`abertura`** (abertura x migração), **`naturezaJuridica`** ("206-2 Sociedade Empresária Limitada"), assessor. Ainda sem client no atendimento-zendesk. **Cuidado:** devolve também senha da prefeitura, chave do Simples, sócios e contas | crm-web `GET /auth/atendimento/{cnpj}/dados-cliente` (`CrmJersey.consultaDadosCliente`, `DadosEmpresaDTO`) | — |
| Municípios atendidos (lista para seletor) | crm-web `.../apps/gerenciamento-faqs/municipios` | `plataforma-crm-web/municipios-atendidos` |
| Dados da Receita (razão social, UF, IBGE, situação cadastral), sem natureza jurídica | heimdall `ms-consulta-simples` | `heimdall/ms-consulta-simples/consulta-cnpj` |
| Processo de abertura por CPF ou `uidc` (não por id) | contabilizei-abertura `/integracao/twilio/processo/cpf|uidc/...` | `contabilizei-abertura/dados-cliente-abertura` |
| Ticket por id; grupos de um usuário; lista de grupos; agentes | Zendesk `api/v2/tickets/:id`, `users/:id/group_memberships`, `groups`, `users` | `zendesk/buscar-ticket-por-id`, `zendesk/agent-groups`, `zendesk/grupos-atendimento-zendesk`, `zendesk/agentes` |

## Processo de abertura de um ticket sem CNPJ

O caminho principal são as **tags do ticket** (dica de um colega, conferida em 27/11/2026):

- `processo_id:<N>`: gravada pelo WhatsApp ativo (`mapProcessoIdTag` em `src/infra/util/whatsapp-mensagem-ativa.util.ts`).
- `processo:<N>`: lida pelo `ObterProcessoDoTicketService` (`src/domain/tickets/services/obter-processo-do-ticket/`), usado ao sincronizar a organização após o ticket ser criado. Não é gravada por este repositório (vem de fora, provavelmente do bot ou de gatilho).
- **Armadilha:** o `ObterProcessoDoTicketService` procura `tag.includes('processo:')`, que não casa com `processo_id:<N>`. Quem precisar do processo tem que aceitar os dois padrões.
- Amostra de prod (últimos 20 mil tickets, 25–27/11/2026, tabela `tickets`): 2.394 com `processo_id:`, 237 com `processo:`, 36 com as duas (sempre o mesmo número). Dos 4.839 tickets sem `organization_cnpj`, 2.040 tinham uma das tags, todos de WhatsApp. Os sem CNPJ e sem tag vêm de e-mail, formulário web e Serviço Web (914/715/404) e 715 de WhatsApp. 555 tickets com CNPJ também tinham a tag.
- Reserva: crm-web `processo/telefone` pelo `requester_phone`.
- A consulta com `created_at` na tabela `tickets` estoura o statement timeout em prod; usar `ORDER BY id DESC LIMIT N`.

A tabela local `tickets` já espelha o ticket com `organization_cnpj`, `organization_plano`, `assignee_id`, `group_id` e `requester_phone`.

## Base inteira (para contar e filtrar)

- `contabilizei-dataflow.saude_empresa.empresa` tem `cnpj`, `plano`, `status`, `regime_tributario`, `uf`, `municipio`, `ibge`, `cnae_principal`, mas é um **retrato mensal** (coluna `periodo`; última carga em 01/11/2026, conferido em 27/11): não serve para dado atual.
- `contabilizei-dataflow.dw_contabilizeiapp.Empresa` (cópia da entidade Empresa da plataforma; última modificação em 27/11/2026 às 10h10, cadência a confirmar) tem `naturezaJuridica`, `abertura` (bool: abertura x migração), `status`, `regimeTributario`, `utilizaCertificadoDigital`.
- `contabilizei-contabilake.operacao_cliente.cnae_empresas` (já lido pelo painel-sync).
- O `src/domain/painel-sync` já tem o motor que copia tabelas do BigQuery para o Postgres por manifest. O banco `painel-assessor` (`dim_cliente`, `dim_cnae`, `dim_certificado`) cobre **só a carteira Experts**: não serve como base geral.

## Sócios da empresa (nome, CPF, telefone, e-mail) — 09/12/2026

- Base inteira, quase atual: `contabilizei-dataflow.dw_contabilizeiapp.Socio` (cópia da entidade `Socio` da plataforma; atualizada no dia, ~520 mil linhas). Filtrar por `cnpjEmpresa` (só dígitos). Colunas úteis: `nome`, `cpf` (só dígitos), `telefone` (DDD + número, sem +55), `email`, `administrador`, `responsavelReceita` (o sócio responsável), `situacaoColaborador`, `categoria`. Um sócio pode vir repetido (linha de cadastro e de pró-labore, ou e-mails diferentes): deduplicar por CPF.
- **Tem muito dado sensível** (RG, CNH, filiação, endereço, remuneração, dependentes): selecionar só as colunas necessárias. A tabela `Responsavel` (`cpf`, `email`, `listaTelefone`, `listaEmpresa`) é o login/responsável da plataforma.
- Uso: completar o contato no contato-service, que exige documento da pessoa no `POST /api/v1/contacts` (ver [[vincular-contato-empresa]]).

## Datastore x outras fontes

O crm-web e a plataforma (`getByCnpj`, `cnae-empresa`) leem o cadastro no Datastore da plataforma (Objectify, `EmpresaFacade.getByCnpj`), em tempo real. Fora do Datastore da plataforma: certificadora (serviço `contabilizei-certificados`), Zendesk (API), tabela `tickets` (Postgres do atendimento-zendesk) e o BigQuery (cópia).

## Lacunas

- Natureza jurídica e tipo de contrato (abertura x migração) em tempo real só pela rota `{cnpj}/dados-cliente` do crm-web, que expõe dados sensíveis: o ideal é uma rota enxuta.
- "Em migração": a plataforma tem `processoMigracaoPendente` no `EmpresaDTO` (`plataforma-web`), mas nenhuma rota do crm-web devolve. A regra (`MigracaoFacade.isProcessoMigracaoPendente`) é: `empresa.isMigracao` e o `ProcessoMigracao` de `empresa.idProcesso` com status diferente de `CONCLUIDO` (validado em 04/12/2026).
- Atualização quase em tempo real da base: o tópico `alteracao-empresa` (publicado pela plataforma; visto em `contabilizeiapp-dev-02`) poderia alimentar uma réplica local; payload e projeto de prod não conferidos.
- Certificadora: a API só distingue Certisign e Soluti; não há fonte geral para GVS, outra ou sem certificado. O épico PRD-164638 (Avisos e Mensagens) não define a fonte: "Fonte oficial de cada dado do cliente" consta como ponto em aberto (lido em 27/11/2026). Soluti, Certisign, GVS, Outra certificadora e Sem certificado são valores do critério Certificadora (emissora do certificado digital do cliente), não status. Decidido em 27/11/2026 (validado com o Luiz Nascimento, da demanda de certificado digital, e fechado com o Cigoline): o critério só oferece Certisign, lido do `certificado/emissor`; qualquer outra resposta, inclusive o padrão SOLUTI, conta como "não é Certisign". MR !267 (PRD-179805).
- **Certificadora real do cliente (validado em 02/12/2026):** a decisão de 27/11 confundiu certificadora "habilitada" (parceira de venda, só Certisign) com a certificadora do certificado do cliente. A real fica em `Configuracao.metaDados.certificadora` (nome da AC lido do arquivo no upload) e `dataValidadeCertificado`, da plataforma. Por cliente: monolito `GET /empresa/auth/cnpj?cnpj=&auth_token=` (já usado pelo `canais-certificado-digital`, com `normalizarCertificadora`). Em lote: `contabilizei-dataflow.dw_contabilizeiapp.Configuracao` (`metaDados_certificadora`, junta por `empresa` = `Empresa.id`). Das 166.492 empresas ATIVO com certificado vigente: Certisign 103.860, Safeweb 53.789, Soluti 5.270, Valid 308 e ~3 mil de outras ACs (Syngularid, Serpro, Consulti...). Uma empresa pode ter mais de uma linha em Configuracao. Implementado em 02/12/2026 (MRs em draft): consulta por ticket pelo monolito `/empresa/auth/cnpj` (`BuscarCertificadoEmpresaService`, mesmo token da `getByCnpj`) com a regra `certificadoraDoCliente` (CERTISIGN, SAFEWEB, SOLUTI, VALID, OUTRA, SEM_CERTIFICADO; vencido ou sem certificado é SEM_CERTIFICADO, vigente sem AC é OUTRA) em atendimento-zendesk !285; alcance com as colunas `certificadora` e `validade_certificado` na `dim_empresa_plataforma` (Configuracao de menor id por empresa, a mesma que a plataforma lê no `ConfiguracaoDAO.getByEmpresa`) em !286; front no zendeskapp-warnings-and-messages !28. Os bots seguem no `certificado/emissor` (certificadora habilitada para venda).
- Status "Em migração" e "Migrada" (achado em 04/12/2026): a fonte é a entidade `ProcessoMigracao` da plataforma (Datastore do `contabilizeiapp`, cópia em `contabilizei-dataflow.dw_contabilizeiapp.ProcessoMigracao`, com `cnpj`, `status`, `dataFinalizacao`, `jiraIssueId`; **tem senhas em `dados_senha*`, nunca selecionar**). Para empresa de migração, `Empresa.idProcesso` aponta para ela, **não** para o `ProcessoAbertura` do contabilizei-abertura (por isso o `jiraStatus` do crm-web só vem para abertura, e o `Empresa.jiraFinalizado` não acompanha a migração: 26.079 de 26.095 migrações ativas com `false`). Status: `NAO_INICIADO`, `EM_PREENCHIMENTO`, `EM_ANALISE`, `APROVADO`, `EMISSAO_CERTIFICADO_DIGITAL`, `CONFIGURACAO_EMISSOR`, `CONFIGURACAO_SERVICOS`, `CONCLUIDO`, `ARQUIVADO`. Retrato das empresas ATIVO de migração em 04/12/2026: 10.642 `CONCLUIDO`, ~267 em andamento, 3 `ARQUIVADO` e 15.183 sem processo (entraram antes de dez/2024, quando a entidade começou). Proposta: Em migração = migração + processo diferente de `CONCLUIDO`/`ARQUIVADO`; Migrada = migração + `CONCLUIDO`. Caminho C em andamento (04/12/2026): crm-web!33 expõe `statusProcessoMigracao` no `dados-cliente` e atendimento-zendesk!296 deriva os dois status (ARQUIVADO = nenhum; o critério Status junta o do cadastro e o da migração, então a migrada continua Ativa). **Armadilha**: `ProcessoMigracao` guarda também a saída do MEI (`tipoProcesso` = `TRANSFORMACAO`), com a empresa em `abertura=false` e `Empresa.idProcesso` apontando para ele; em 04/12/2026 eram ~1,5 mil (1.393 `CONCLUIDO`). Para não chamar de migração, o crm-web!33 devolve também `tipoProcessoMigracao` e o !296 só deriva Em migração/Migrada quando ele é `MIGRACAO` (mesmo critério do aida-back). `REPROVADO` também conta como nenhum dos dois; `NAO_ATENDE_REQUISITOS` (4 empresas) e `PENDENTE` ainda caem em Em migração.
- Não há busca de processo de abertura por id.
- O `back-worker` (`/experts/dados-empresa`) não é chamado direto pelo atendimento-zendesk: só o `experts-nfs` o usa.

## Base do alcance já existe no painel-assessor (27/11/2026)

O alcance do Avisos e Mensagens (PRD-179459) não precisou de manifest novo: o banco do painel-assessor já recebe do painel-sync, no grupo diário e para **todos os clientes ativos** (`status_atual = 'ATIVO'` na `tb_matriz_clientes_painel_assessor`), as tabelas `cliente_resumo` (plano, tipo_cadastro, regime_tributario, natureza_juridica, uf, cidade por nome) e `dim_cnae_cliente` (codigo_cnae). Lacunas: sem código IBGE da cidade, sem ramo de atividade, sem clientes inativos ou em ativação. O formato dos valores (ex.: plano "Premium" x "PREMIUM") não foi conferido em prd: o usuário não tem acesso ao dataset `contabilizei-contabilake.expert_dm_painel_assessor` no BigQuery, e o banco do painel-assessor não está no `~/.pg_service.conf`.

## Tabelas oficiais de CNAE, natureza jurídica e cidade (PRD-180303, 01/12/2026)

As listas dos critérios do Avisos e Mensagens ficam embutidas em `src/domain/zendeskapps/warnings-and-messages/tabelas/` (TSV dentro de template string, para o Prettier não reformatar), com o código como valor gravado:

- CNAE 2.3 (1.332 subclasses, descrição em caixa alta na fonte): `https://servicodados.ibge.gov.br/api/v2/cnae/subclasses`.
- Municípios (5.571, com UF): `https://servicodados.ibge.gov.br/api/v1/localidades/municipios`.
- Natureza jurídica (103 códigos, inclui antigos e duplicados como 2076/3131/4081): o site da CONCLA devolve 403 para acesso automatizado e os dados abertos do CNPJ da Receita saíram de `arquivos.receitafederal.gov.br/dados/cnpj/dados_abertos_cnpj/` (404, virou um compartilhamento SERPRO+). O que funciona é o diretório público da Base dos Dados no BigQuery: `bq --project_id=contabilizei-data query --nouse_legacy_sql 'SELECT id_natureza_juridica, descricao FROM basedosdados.br_bd_diretorios_brasil.natureza_juridica'`.

## Base inteira com o mesmo dado da consulta: `dw_contabilizeiapp.Empresa` (conferido em 02/12/2026)

`contabilizei-dataflow.dw_contabilizeiapp.Empresa` é a cópia da entidade Empresa do Datastore (a mesma origem do crm-web `dados-cliente` usado na consulta por ticket): 308.458 linhas (ATIVO 178.088, INATIVO 129.358, RASCUNHO 726, TRIAL 280), recriada no dia da consulta (cadência exata a confirmar). Tem `cnpj`, `status`, `enderecoEmpresa_codIbge` e `enderecoEmpresa_municipio`, `ramosAtividade`, `naturezaJuridica`, `abertura`, `regimeTributario`, `utilizaCertificadoDigital` (sem o emissor). Serve para levar cidade (IBGE), ramo e status além de ATIVA para a base do alcance por um manifest do painel-sync. Certificadora (só por CNPJ no `contabilizei-certificados`) e processo de abertura (tags do ticket / contabilizei-abertura) continuam sem base em lote.

## Valores da coluna de detrator nos 2 ciclos (`cliente_resumo`)

`nps_apontamento_ultimos_dois_ciclos` é texto: "SEM APONTAMENTO", "DETRATOR 1X (ULTIMOS 2 CICLOS). ATENÇÃO" (uma das 2 últimas notas detratora) e "DETRATOR RECORRENTE (ULTIMOS 2 CICLOS). PRIORIZAR CONTATO" (as duas). Detrator nos 2 ciclos = só RECORRENTE; `startsWith('DETRATOR')` pega os dois. Como conferir sem acesso à matriz em prd: a `cliente_resumo` do banco de dev (`service=dev_crm_painel_assessor`) é carregada da matriz de prod (origem fixa em `contabilizei-contabilake`), com volume de prod; a origem `engajamento.nps_base_usuarios` é legível pela conta pessoal (a matriz `expert_dm_painel_assessor` não é). Contagens de 07/12/2026 na nota [[PRD-180705]].
