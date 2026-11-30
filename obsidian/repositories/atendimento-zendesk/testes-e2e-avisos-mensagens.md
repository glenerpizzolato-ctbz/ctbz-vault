---
name: testes-e2e-avisos-mensagens
description: "Como testar em dev a API de Avisos e Mensagens (PRD-179459): chamada pelo Kong com JWT, massa de teste (tickets por plano, processo nas tags, base do alcance no painel_assessor), pré-requisitos e o defeito do processo com 16 dígitos"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - avisos-e-mensagens
  - tests
criado_em: 2026-11-30
---

# Testes E2E da API de Avisos e Mensagens em dev

O plano completo (mapa A a G com viabilidade) está na descrição da [PRD-180109](https://contabilizeicontabilidade.atlassian.net/browse/PRD-180109).

- **Chamada:** `https://api-dev.contabilizei.com.br/zendesk/atendimento/zendesk/apps/warnings-and-messages/api/v1/zendeskapps/warnings-and-messages/...` com JWT HS256 do consumer dos apps (`sub` como texto, igual ao `x-zendesk-user-id`). Trocar o `sub` simula Publicador, Leitor, assignee ou outro agente. Detalhes em [[autenticacao-kong-jwt]].
- **Massa de tickets (dev, 30/11/2026):** `tickets` tem 22,6 mil linhas, 18,5 mil com CNPJ; `organization_plano` já traz o plano (BASICO 483 CNPJs, AVANCADO 365, PREMIUM 32, expert_essencial 15, expert_pro 5, multibenefícios 2; grafias misturadas, ex.: `Premium` e `PREMIUM`). Para UF, regime, natureza e ramos, usar a skill `autenticar-empresa-whatsapp` com `--env dev` (telefone do ticket) ou uma mensagem-sonda com um critério só.
- **Processo de abertura nas tags:** os ids em dev têm **16 dígitos** (`processo:5330262600712192`, id longo do Datastore). O catálogo aceitava só até 12 (`processoValido` em `regras/catalogo.ts`): defeito D1 do plano.
- **Base do alcance em dev:** o database `painel_assessor` fica na mesma instância do `dev_crm_atendimento_zendesk` (`contabilizei-crm-dev`, proxy `sql_crm_dev`, porta 5434), mas com outro usuário: o `.pg_service.conf` só tem o banco operacional, então o SQL de conferência precisa da credencial do painel.
- **Envs:** as variáveis de cada serviço vêm do ConfigMap (`ctbz/devops/recursos/k8s-configmap`, `crm-dev/atendimento-zendesk-dev.yaml` e `crm-prd/atendimento-zendesk-prd.yaml`); secret vem do Secret Manager e precisa também da permissão no `ctbz/devops/recursos/vault-roleset` (`atendimento-zendesk-<env>.hcl`). A `DATABASE_URL_PAINEL_ASSESSOR` já existia desde 15/10/2026 (Hub de Eficiência) nos dois repos, em dev e prd. As únicas envs novas do Avisos e Mensagens, `APP_MODULES_WARNINGS_AND_MESSAGES_GRUPOS_PUBLICADOR`/`_LEITOR` (dev `32135080911900`/`32135065202332`, prd `32134947702940`/`32134932901532`), **não estavam no ConfigMap** em 30/11/2026: sem elas ninguém tem papel e as rotas dão 403. Não são secret, então não precisam do `vault-roleset`. Adicionadas em dev e prd pelo k8s-configmap!449 (30/11/2026).
- **Outros pré-requisitos em 30/11/2026:** migration `20261127120000_create_avisos_mensagens` ainda não aplicada em dev; URL do serviço de abertura em dev a confirmar.

## Execução de 30/11/2026 (resultado na PRD-180109, com anexo)

- **Harness:** script Python só com a biblioteca padrão que assina o JWT (`JWT_SECRET_KEY` de dev lido do GitLab do projeto `zendeskapp-warnings-and-messages`, guardado com permissão 600 no scratchpad) e grava cada chamada em JSONL. Planilhas geradas com o `xlsx` do `node_modules` do atendimento-zendesk. Mensagens com o prefixo `[E2E PRD-180109]` e inativadas no fim.
- **Papel:** o 403 `sem_permissao` inicial era o pod antigo, de antes do ConfigMap. As envs podem ser conferidas com a VPN: `kubectl -n crm-dev exec <pod> -c atendimento-zendesk-dev -- printenv APP_MODULES_WARNINGS_AND_MESSAGES_GRUPOS_PUBLICADOR`. Em dev, o Glener é o único membro dos grupos Editor e Leitor (descoberto pela própria rota de alcance ATENDENTE). O token do sandbox na coleção `experts-bruno/zendesk-api` estava inválido (401).
- **A4 (só Leitor):** rodado em 30/11 tirando o Glener do grupo Editor na instância de dev (`contabilizei1637606740.zendesk.com`, a do `APP_SERVICES_ZENDESK_URL`); passou 13/13 (leituras, alcance e avisos de ticket de outro guardião liberados; cadastro, edição, status e planilha com 403 `sem_permissao`). Armadilha: a remoção do grupo no Zendesk precisa ser salva; sem isso a API continua vendo Publicador e as escritas passam. O papel vem do Zendesk com cache de 60 s por agente; a contagem de membros na rota de valores de `grupo_atendimento` tem cache próprio e pode demorar a refletir. Script `bloco_a4.py` no anexo da PRD-180109.
- **D5 e D9 sem depender do Zendesk:** simular com UPDATE temporário na tabela `tickets` do banco de dev (`dev_crm_atendimento_zendesk`, proxy `sql_crm_dev`) e desfazer no fim. D5: `organization_cnpj` = CNPJ válido inexistente (ex: 11222333000181) → aviso "CNPJ não encontrado no cadastro.". D9: `assignee_id` = outro agente e consulta com o `sub` do assignee real (sem papel) → 200 pela conferência do assignee atual no Zendesk. Se o crm-web de dev estourar os 3 s, o log mostra `Status: N/A` e basta repetir.
- **Commitlint do repo:** o corpo do commit tem limite de 100 caracteres por linha (`body-max-line-length`), então quebrar as linhas do corpo, ao contrário da preferência geral de não quebrar.
- **Correções:** D1 no !270 (PRD-180209) e D2 no !271 (PRD-180210); MEI segue sem valor no catálogo até decisão.
- **Dados das empresas de dev:** a skill `autenticar-empresa-whatsapp` (`telefone-cnpj ... --env dev --raw`) traz plano, UF, município, `regimeTributario`, ramos e `abertura`. A coluna `tickets.organization_plano` pode estar desatualizada (57664833000174 aparece BASICO no ticket e é AVANCADO no cadastro). CNAE e natureza foram achados por busca binária na rota de alcance (`cnpj é X E cnae é [lista]`).
- **Defeitos achados:** D1 (processo de 16 dígitos), **D2: o crm-web devolve o enum `RegimeTributario` da plataforma (`SIMPLES`, `LUCRO_PRESUMIDO`, `MEI`), não `SIMPLES_NACIONAL`**, então o regime do Simples nunca casa (também na base do alcance: 0 no Simples); **D3: a natureza jurídica da base do painel não casa com nenhum código** (provável descrição sem o código "206-2").
- **Ambiente:** crm-web e nfse de dev (App Engine) passam de 3 s de vez em quando, e a lista do cliente volta com `aviso`/`servico` (falha isolada); repetir a consulta resolve. A abertura de dev (`contabilizei-abertura-teste.uc.r.appspot.com`) responde 500 para processo inexistente. O `painel_assessor` de dev tem o volume de prd (177.518 ativos); a carga fria do alcance leva ~14 s.
