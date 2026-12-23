---
name: prcs-indice
description: "Índice dos playbooks de PRC (soluções de chamados recorrentes) por canal"
metadata:
  type: reference
tags:
  - prc-indice
---

# PRCs

Playbooks de chamados (PRC) já investigados: **uma nota por problema** (não por chamado), com sintoma, causa, como confirmar/resolver e a ACR para vincular. Os chamados PRC-xxxxx em que a solução foi aplicada ficam em `ocorrencias`.

## Estrutura

- `itens/<ACR> - <sintoma>.md` — uma nota por problema; o nome do arquivo é a chave da ACR seguida do sintoma (a melhor chave de busca). A classificação fica no front-matter.
- [[PRCs.base|Tabela filtrável (Obsidian Bases)]] — ordenada pelos problemas mais recorrentes.

## Como usar

- **Ao resolver um PRC:** procurar aqui um playbook do mesmo problema. Se existir, adicionar o chamado em `ocorrencias`, atualizar `qtd_ocorrencias`/`ultima_ocorrencia` (data de criação do chamado) e enriquecer a nota se houver algo novo. Se não existir, criar `itens/<ACR> - <sintoma>.md` com o mesmo front-matter e adicionar a linha abaixo.
- **Comunicar sobre PRCs:** mensagens sobre PRCs (andamento, repasses, pedidos ao time) vão para o [chat dedicado de PRCs](https://mail.google.com/mail/u/0/#chat/space/AAQAfFlovh4) (ver [[_comunicacao-indice|Comunicação]]).
- **Responsável do PRC:** sempre que um PRC for desenvolvido (investigado, resolvido, concluído com `Solved`) ou arquivado por nós, atribuí-lo ao Glener (`assignee` = accountId `712020:71b4f148-e139-4098-b2b0-0fe4e7a37cf1`, pelo `editJiraIssue`) antes da transição final, sem perguntar. Os PRCs da fila chegam sem responsável; sem isso, o chamado fecha sem dono. Não vale para PRC transferido a outro squad (aí só se troca o Assigned Squad).
- **PRC duplicado:** se o pedido já foi tratado em outro PRC (ex: o `reason` do opt-out no contato-service guarda o PRC que o gravou), prefixar o título com `[DUPLICADO <PRC original>]`, criar o link `Duplicate` (a duplicada *duplicates* a original) e o `Problem/Incident` com a ACR da original, atribuir ao Glener, comentar e arquivar (`Archived`, 201, sai direto de To-do), sem preencher os campos do `Solved`. Exemplo: PRC-154410.
- **Transferir um PRC para outro squad:** não usar a transição `Transferido` nem mudar o status: o PRC fica em `TODO` e só se troca o campo **Assigned Squad** (`customfield_18419`) para o squad de destino (ex: `Fiscal`).
- **PRCs do AIDA vão para `IA - Atendimento`:** PRC cujo problema é do AIDA (a IA de atendimento, projetos GCP `aida-stg`/`aida-prd`) não é tratado por nós: transferir trocando o **Assigned Squad** para `IA - Atendimento` (`customfield_18419`, `{"id": "39241"}`), pela regra de transferência acima. No Jira, o nome da opção é com hífen (`IA - Atendimento`); `"IA Atendimento"` sem hífen dá erro na JQL.
- **Concluir uma ACR (tipo `Análise de Causa raiz`):** de `Backlog`, o único status de conclusão direto é `Archived`. Para ir a `Concluído`, seguir `Priorizar` (201) → `To-do` (661) → `Detalhar Hipótese` (481, status `Detalhamento`) → `Finalizar` (651). O `Finalizar` exige `Qual a origem do problema?` (`customfield_25658`), `Causa Raiz do Incidente/Defeito` (`customfield_21524`), `Item novo ou legado?` (`customfield_34238`), `Produto e Subproduto` (`customfield_35839`, cascata) e `Critérios para aceite` (`customfield_18415`, em ADF, não string), além de `A causa raiz é crítica?` e `Assigned Squad`. Ao concluir, uma automação troca o responsável para `SVC-Robo Ativacao e Fluxo Auto`.
- **ACR `Produto incompleto` gera um card sozinha:** ao concluir, uma automação cria uma `Melhoria do produto` com o mesmo título, no Backlog, sem responsável, ligada à ACR (demora mais de 20 s; ex: PRD-184037, da ACR PRD-184036). Esperar por ela antes de criar a demanda à mão, para não duplicar.
- **Reclassificar uma ACR já concluída:** os campos de classificação continuam editáveis em `Concluído` pelo `editJiraIssue`, sem reabrir. Valores úteis: origem `Não foi identificado problema no produto` (`38670`), `Produto incompleto` (`38493`), `Defeito` (`38495`); causa `Não se aplica` (`55046`), `Falha de codificação` (`55023`), `Requisitos mal definidos` (`55042`), `Regra de negócio desatualizada` (`55550`). Deixar um comentário explicando o ajuste.
- **Cancelar um defeito (tipo `Defeito`):** o fluxo não tem `Cancelado`; usar a transição `Archived` (421), com o motivo em `customfield_18509` em ADF (string dá 400), e comentar apontando a ACR.
- **Campos do `Solved` (transição 121, sai de `Em Andamento`):** `Ofensor do Chamado` (`customfield_21097`) é campo de rótulos: passar lista de strings sem espaço (ex: `["ultimate"]`); objeto `{name}` dá 400 "A categoria não pode conter espaços". `Classificação do chamado (N3)` (`customfield_18430`) é cascata (`"Experts - CRM / WhatsApp - Comportamento não esperado"`).
- **Sentido do link PRC ↔ ACR:** o `Solved` só passa se o PRC estiver **is caused by** a ACR ("É preciso vincular um card de causa ... Caused By"). No `createJiraIssueLink` (`Problem/Incident`): `inwardIssue` = **ACR**, `outwardIssue` = **PRC**. O sentido inverso (como o que a automação criou entre PRC-151642 e PRD-174011) não vale para fechar, e a MCP não tem operação para apagar link: o errado precisa ser removido pela tela.
- **ACR:** em `acr`, usar link `"[[PRD-xxxxx]]"` quando a ACR tiver nota em [[_prds-indice|PRDs]] (e adicionar o playbook em `prcs` da nota do PRD); senão, só a chave.

## Vocabulário

- **comandos:** (opcional) scripts de skills que a execução de PRCs do BahCode pode rodar sozinha naquele playbook, inclusive gravando em prd; sem a lista, ela só consulta
- **canal:** `wpp`, `email`, `chat` (lista; um problema pode envolver mais de um canal)
- **dominio:** mesmo vocabulário dos PRDs (ver [[_prds-indice|PRDs]])
- **sistemas:** sistemas envolvidos, em kebab-case (ex: `zendesk`, `meta`, `crm`, `contato-service`, `experts-service`, `atendimento-zendesk`)
- **acr / ocorrencias / qtd_ocorrencias / ultima_ocorrencia:** ACR(s) a vincular e chamados em que o problema apareceu

## WhatsApp

- [[PRD-134632 - Meta não entrega mensagem - healthy ecosystem engagement (131049)]] — Meta barra ativo WPP (erro 131049, limite de marketing/reclassificação de template); confirmar em `mensagem_ativa_status`, retentar só após 24h; vincular à ACR PRD-134632 · 3 ocorrências
- [[PRD-168944 - Cliente não quer receber pesquisa (CSAT e-ou NPS)]] — CSAT e NPS → opt-out `SURVEY` por contato no admin (contato-service), sem INSERT na `blocklist` (não é lida desde a virada do CSAT, PRD-182047); e-mail respeita o opt-out; vincular à ACR PRD-168944; opt-out é por par telefone + CNPJ ; duplicado → `[DUPLICADO <PRC>]` + Archived · 5 ocorrências
- [[PRC-155098 - CSAT sai mesmo com o atendimento transbordado]] — pesquisa sai apesar do transbordo; rodar a skill `analyze-csat-overflow` para achar a regra; no PRC-155098 foi EXPBKO sem `due_date` no momento do motor (SLA preenchido depois); sem ACR ainda · 1 ocorrência
- [[PRD-103649 - Cliente recebe notificações WPP com dados de outra empresa]] — telefone do cliente vinculado a outra empresa; checar usuários do telefone na Zendesk, mesclar duplicados; se Zendesk ok, chamado no CRM para validar base de envios; ACR PRD-103649 · 1 ocorrência
- [[PRD-151519 - Cliente com mais de um contato cadastrado com mesmo telefone na zendesk]] — ticket perdido por contato duplicado na Zendesk; buscar `*<8 dígitos>` no front admin e mesclar (só contatos sem org/e-mail)
- [[PRD-151519 - Contato na Zendesk com nome de ex-sócio ou dados de outra empresa do cliente]] — contato com nome de ex-sócio ou e-mails de outra empresa do cliente; descobrir sozinho pela API da Zendesk (org por CNPJ, usuários por telefone e nome, identidades, domínio do e-mail) e pela plataforma (telefones e responsável por empresa) e propor plano de antes e depois (mesclar, mover e-mails, renomear, trocar telefone na plataforma); ACR PRD-151519 · 2 ocorrências
- [[PRD-172999 - Cadastro de telefone internacional]] — cliente no exterior pede cadastro de telefone com DDI ≠ +55; o Claude cadastra sozinho pela skill `create-international-phone` (sem front), vincula à ACR (Rotina) PRD-172999 e fecha com `Solved` · 6 ocorrências
- [[PRD-174011 - Cliente não recebe notificação do agrupamento de guias]] — grupo_guia nunca chegou a SUCESSO_AGRUPAMENTO (sem guia ou guias emitidas depois do dia 15/vencimento, `GUIAS_AGUARDANDO_GERACAO` não é retentado); ou empresa sem grupo por plano; rodar a skill `analyze-company-tax-notifications`; ACRs PRD-174011 e PRD-179702 · 3 ocorrências
- [[PRD-181977 - Cliente Básico ativo recebe número não cadastrado no WhatsApp (sem Jira de abertura finalizado)]] — desde 30/11 o reply `Wpp Shared | Id Empresa Auth` manda Básico sem Jira de abertura finalizado (empresa migrada) para Id Ativacao → OTP → "número não cadastrado"; confirmar no log da conversa da Ultimate (`jiraFinalizado: false`, `statusJira: null`); correção é no bot (defeito PRD-181978); ACR PRD-181977 · 3 ocorrências
- [[PRD-169300 - Dado já está correto - PRC sem ação necessária]] — pedido já atendido/dado já correto (ex: nome do cliente na Zendesk já atualizado); comentar com print, vincular à ACR PRD-169300 e arquivar (`Archived`, 201) · 3 ocorrências
- [[PRC-157804 - Cliente Experts em abertura cai no grupo AIDA Ativação BP]] — Experts com empresa ativa em abertura que escolhe 'Falar com minha Assessoria' no menu sem Jira é derrubado pelo bot no grupo de IA de Ativação BP (o `plano` do processo fica vazio no ramo da empresa → ramo BP); começou em 24/10, a PRD-176795 só trocou o destino para o 24/7; correção no `Wpp Shared | Ativacao Inbound` (defeito PRD-184005); ACR PRD-184004 · 1 ocorrência
- [[PRD-184036 - Cliente BP que responde ao aviso de NF recorrente cai no Grupo Padrão Experts]] — o `experts-nfs` envia o ativo `nf_recorrente_*` com integração e fila de Experts fixas, mesmo para recorrência BP (`is_bp`); correção proposta: CORE + INBOUND + AIDA Geral [WhatsApp] [BP], na demanda PRD-184038; ACR PRD-184036 · 1 ocorrência

## E-mail

- [[PRD-151519 - Cliente não recebe e-mail do Zendesk - e-mail principal digitado errado (550 5.1.1)]] — respostas do ticket rejeitadas com 550 5.1.1 porque o e-mail principal do perfil no Zendesk tem erro de digitação e o certo ficou como secundário; tornar o certo principal e o CS reenviar; ACR PRD-151519 · 1 ocorrência
- [[PRD-167733 - Cliente não consegue enviar email - cai no spam do atendimento.experts]] — e-mail do cliente para atendimento.experts@ cai no nosso spam (Google), sem bounce; quem abriu resgata pelo [formulário de resgate do spam](https://sites.google.com/contabilizei.com.br/resgate-spam-experts) (só acha o que caiu no spam nos últimos 30 dias; se não achar, cliente reenvia e roda de novo, e só então novo PRC); fechar na ACR PRD-167733 com a mensagem padrão marcando o reporter · 6 ocorrências
- [[PRD-168944 - Cliente não quer receber pesquisa (CSAT e-ou NPS)]] — CSAT e NPS → opt-out `SURVEY` por contato no admin (contato-service), sem INSERT na `blocklist` (não é lida desde a virada do CSAT, PRD-182047); e-mail respeita o opt-out; vincular à ACR PRD-168944; opt-out é por par telefone + CNPJ ; duplicado → `[DUPLICADO <PRC>]` + Archived · 5 ocorrências
- [[PRD-168171 - Cliente não consegue enviar email - bloqueio de spam no provedor do cliente]] — provedor do cliente (Microsoft) barra como spam, NDR 5.7.520 AS(4810); orientar contornos; ACR PRD-168171
- [[PRD-180493 - Cliente não recebe e-mail do atendimento - cadastro duplicado no Zendesk (WhatsApp sem e-mail)]] — respostas públicas não chegam porque a conversa paralela, aberta a partir do WhatsApp, herdou o perfil do Zendesk sem e-mail; unificar os perfis, orientar o CS (e-mail como solicitante) e evidenciar um envio automático do email-service posterior à reclamação · 3 ocorrências
- [[PRD-165493 - Cliente não recebe e-mail - caixa do destinatário cheia (552)]] — resposta do ticket volta com "552, caixa de entrada do destinatário cheia" (MAILBOX_FULL); problema do provedor do cliente, indevido; confirmar `552` nos comentários do ticket no atendimento-zendesk, comentar a orientação ao solicitante e fechar `Solved` como indevido na ACR PRD-165493 · 3 ocorrências
- [[PRD-165493 - Cliente não recebe e-mail do Zendesk sem falha de entrega (spam ou CC com e-mail digitado errado)]] — respostas do ticket saem sem falha (`delivery_status` none na Email Notifications API, com `Accept: application/json`); causa em CC com domínio digitado errado (ex: `outllok.com`, que aceita tudo e vaza para terceiro), CC sem e-mail ou spam do cliente; comentar orientações ao CS, Started → Solved como indevido na ACR PRD-165493 · 1 ocorrência
- [[PRD-174011 - Cliente não recebe notificação do agrupamento de guias]] — grupo_guia nunca chegou a SUCESSO_AGRUPAMENTO (sem guia ou guias emitidas depois do dia 15/vencimento, `GUIAS_AGUARDANDO_GERACAO` não é retentado); ou empresa sem grupo por plano; rodar a skill `analyze-company-tax-notifications`; ACRs PRD-174011 e PRD-179702 · 3 ocorrências

> [!info] Colunas do board (Engenharia Canais - PRCs, board 13246) → status
> `pronto para triagem` = `Backlog`; `Pronto para ajuste manual` = `To-do`; `ajuste manual em andamento` = `Em Andamento`; `ajuste manual Pausado` = `Paused`; `Com time de dev / acr / fornecedor` = `Aguardando Dev` + `Aguardando fornecedor`; `Com time de Negócio` = `AGUARDANDO NEGÓCIO`; `problema do cliente resolvido` = `Concluído`; `transferido ou arquivado` = `Transferido` + `Archived`. Os PRCs sem dono das colunas de entrada saem de `getJiraBoardIssueData` (boardId 13246) com a JQL `status in (Backlog, "To-do", "Aguardando fornecedor", "Aguardando Dev") AND assignee is EMPTY`; a aba PRCs do BahCode lista esses e os mapeia de hora em hora contra os playbooks daqui.

> [!warning] Armadilha do board (Engenharia Canais - PRCs)
> A transição `Started` (To-do → Em Andamento, coluna "ajuste manual em andamento") reatribui o card para quem a executou. Para deixar o card com outra pessoa, atribuir **depois** de mover.

## Indevidos (outro time)

- [[Indevido - Troca do responsável da empresa (Onboarding e Retenção)]] — pedido de troca/alteração do responsável (sócio) da empresa é de Onboarding e Retenção; fechar como indevido (squad errada; `Solved` com Indevido `22183` e "Envio de orientações (indevido)" `17921`) com o comentário padrão: a própria operação faz pelo SSO e depois admin `man-responsavel`, e a Zendesk só é atualizada depois que a plataforma estiver correta; ACR de indevidos PRD-77741 · 1 ocorrência

## Chat

- [[PRD-177716 - IA para de responder no chat web quando o cliente loga no meio da conversa]] — o solicitante muda de "Web User" para o cliente e as mensagens chegam pela conversa antiga; o aida-back descarta com "nao agendada (ticket inativo)"
- [[PRD-176094 - Ticket de chat web cai na Ouvidoria sem o cliente pedir]] — `sys_grupo_ouvidoria` vem do `zen:ticket:tags` do widget (botão Reclamação/Elogio, localStorage), não da Ultimate; confirmar no `ChatStartedEvent.control_context` dos audits e no Mixpanel; navegação no widget pelos logs do crm-prd (elegibilidade → AuthController); ACR PRD-176094 · 1 ocorrência
