---
name: testar-bot-whatsapp
description: "Receita para testar os bots de WhatsApp da Ultimate em prd com o WhatsApp do Glener: o Claude NÃO acessa o WhatsApp Web, pede ao Glener para enviar/responder e espera a confirmação; fugir do rollout da IA, achar o ticket e o grupo pela API do Zendesk, fechar sem CSAT e evidência no Jira"
atualizado_em: 2026-11-19
metadata:
  type: reference
tags:
  - ultimate
  - testes
  - whatsapp
  - zendesk
---

# Testar o bot de WhatsApp em prd (receita)

Montada nos testes de 2026-11-16 ([[testes-roteamento-n1-ativacao]]). Scripts em `~/ctbz-vault/obsidian/ultimate/scripts/`.

> [!IMPORTANT]
> **Não acessar o WhatsApp Web do Glener** (pedido dele em 2026-11-19). O Claude não abre o WhatsApp Web pelo claude-in-chrome, não lê as conversas e não envia mensagens por script. Em todo passo que envolve o WhatsApp, **pedir ao Glener** para enviar ou responder (dizendo exatamente o texto e, quando importar, o momento) e **ficar aguardando** a confirmação dele no chat ("enviei", "o bot respondeu X") antes de seguir. O resultado é conferido pelo lado do Zendesk e da Ultimate (scripts e logs abaixo), não pela tela do WhatsApp.

> [!NOTE]
> **Exceção autorizada em 2026-12-15 (PRD-182915):** o Glener liberou o Claude a conversar com o bot pelo WhatsApp Web dele no claude-in-chrome, ciente de que os Termos do WhatsApp proíbem uso por meios automatizados (risco de banimento do número). Vale só quando ele autorizar na conversa; volume baixo, só a conversa com o bot, sem ler outras conversas.

## Dados fixos

- Telefone de teste (Glener): `+555596981032`. End-user no Zendesk: `21878313229212` (tickets em https://contabilizei.zendesk.com/agent/users/21878313229212/requested_tickets).
- Bot: número `+55 41 4101-0021`, conversa `[prd] ctbz zendesk 41 41010021 main` no WhatsApp do Glener (botId `66c6220557465548f3ff0d6e`). Quem conversa é o Glener.
- O usuário do Zendesk está na organização de testes `5405377070236` ("Contabilizei - Squad Engenharia Canais - Testes"), cujas tags (`jira_finalizado`, `jira_não_finalizado`, `expert_essencial`…) entram em todo ticket.

- **Armadilha (2026-12-15):** o end-user `21878313229212` está inativo no Zendesk desde 2026-12-09 (`active: false`, saiu da organização de testes), e a listagem de tickets dele volta 404, quebrando o `zd_tickets.py` e a skill `clean-zendesk-test-tickets`. **Não foi criado um end-user novo**: as identidades do WhatsApp de teste (messaging e os dois formatos do telefone) estão num end-user de um **cliente real** (criado em 2020, com outro telefone e e-mail próprios), então os tickets de teste saem no perfil e na organização dele (ex: ticket 30725310). Depois de recriar o usuário de teste (`32618963409436`, 2026-12-15), o ticket seguinte já caiu nele, mesmo com as identidades antigas ainda no cliente; conferir o requester a cada teste. Sessão do bot só expira após 1h sem interação (`inactivityDuration` 3600 s, `sessionDuration` 7200 s em `bot/get-bot`); para encerrar no meio, o caminho do menu de inativos é escalar (Outro assunto → Outro assunto).

## Ciclo por cenário

1. **Preparar o dado** (ex: status do SOCI pelo MCP do Jira) e conferir o que o bot vai ler: `python3 scripts/processos_bot.py +555596981032 <idProcesso>` (contagem e dados de processo pelo gateway, com as credenciais da skill `find-companies-by-phone`).
2. **Baseline de tickets:** `python3 scripts/zd_tickets.py 1` (último ticket do requester, com grupo e tags).
3. **Pedir a conversa ao Glener:** dizer o texto a enviar (ex: "Oi") para o bot `41 4101-0021` e perguntar antes se há **CSAT pendente** na conversa. Se houver, ele encerra: **o Claude não responde CSAT**, porque polui a métrica real. Depois do pedido, aguardar a confirmação dele; não seguir sem ela.
4. **Fugir do rollout da IA** de Ativação Experts ([[rollout-ia-ativacao]]): pedir que o Glener envie a mensagem com o relógio no segundo **:30** (o segundo é o mesmo em UTC e no horário local). Se o bot responder "Seu atendimento anterior já foi finalizado…", pedir para mandar de novo no próximo :30. Para saber o que o bot respondeu, perguntar ao Glener ou ler os comentários do ticket pela API do Zendesk.
5. **Grupo:** `python3 scripts/zd_tickets.py 3 --since-id <baseline>`.
6. **Fechar sem CSAT** (com a tag `ticket_teste` também, pedido do Glener em 2026-12-15): `python3 scripts/zd_fechar_sem_csat.py <ticketId>`. Ele confere o requester, grava `sys_csat_survey_sent` + `sys_csat_response_exp` **antes** de pôr `closed` (os gatilhos de CSAT Experts `27492316041500` e Ativação `29997958429596` não disparam quando o ticket já tem `sys_csat_survey_sent`; `sys_nao_oferecer_csat` só vale para o CSAT BP). Ticket atribuído a agente humano: fechar logo.
7. **Prints/GIF:** quem grava é o Glener, no WhatsApp dele (o Claude não captura a tela do WhatsApp). Se ele mandar um GIF com a lista de conversas aparecendo, recortar com `python3 scripts/crop_gif.py <raw.gif> <final.gif>` e **conferir a folha `.sheet.png` antes de subir**: as conversas pessoais não podem aparecer.
8. **Evidência no Jira:** `uploadAttachmentToJiraIssue` (fase 1) → rodar o `curl` → `addOrEditJiraIssueComment` com `contentFormat: html` + `inlineFileId`/`inlineFileCollection`. Ao trocar o GIF de um comentário (edição com outro `inlineFileId`), o Jira remove o anexo antigo.

## Tags que bloqueiam pesquisa (levantado em 2026-12-15, 2.905 gatilhos ativos)

- **CSAT Experts/Ativação/IA** (`17424208515100`, `27492316041500`, `29997958429596`, `24540392687772`, `30533613116828`, `21936256199836`): `sys_csat_survey_sent` ou `sys_csat_response_exp`.
- **CSAT BP / canais ON / Contador Parceiro** (`21428234974876`, `31330099180572`, `16809594096668`, `21428468061340`): `sys_nao_oferecer_csat` (também `fup_canal_off_block_csat`, `crm_807_closed`).
- `crm_807_closed` aparece em quase todos (inclusive webhooks de CSAT), mas é a tag do comunicado CRM-807 (posta pelo gatilho `31077508345884`): não usar como bloqueio genérico.
- **NPS:** nenhum gatilho do Zendesk dispara NPS por ticket; ele sai por ciclo pelo `experts-ms-nps`/`invite-nps-whatsapp`, e não achei tag de ticket que o bloqueie.
- Para fechar teste sem pesquisa: `sys_csat_survey_sent` + `sys_csat_response_exp` + `sys_nao_oferecer_csat` antes do `closed` (o `zd_fechar_sem_csat.py` já faz).

## Para entender por onde a conversa passou

Logs de conversa do dashboard da Ultimate, com as variáveis setadas: [[logs-conversa-ultimate]]. Por que o bot foi para tal grupo/IA: [[endpoints-autenticacao-bot]], [[rollout-ia-ativacao]], [[menu-inic-experts-ramificacoes]].

- **Scripts dos testes de telefone internacional (2026-12-16, em `ultimate/scripts/`):** `consulta_cnpj.py CNPJ…` (status, motivo, plano e `empresaInativa` pela consulta CNPJ do bot), `flags_tel_teste.sh [CNPJ…]` (troca os vínculos do telefone de teste na `flags_telefone_internacional` de prd numa transação; sem argumento, limpa) e `zd_fechar_teste.py [id] [--after ID]` (fecha o ticket de teste com as tags anti-CSAT e `ticket_teste`). Ticket automático do Ultimate (grupo Default Ultimate Bot, já resolvido) não aceita edição pela API (422, o responsável não tem permissão): deixar como está.
- **Armadilha da AIDA no BP:** o usuário de teste está na organização da empresa Experts `12996446000105`. Com um CNPJ BP na sessão, o Ultimate derruba certo na AIDA Geral, mas a AIDA lê o CNPJ da organização e transfere para o transbordo (ex: ticket 30732955).

## Armadilha: ativo especial pendente

Se o telefone tiver uma `mensagem_ativa` habilitada e dentro da validade (banco `prd_crm_atendimento_zendesk`, `destino = '+555596981032'`, `habilitado` e `criado_em + validade_em_minutos >= now()`), a conversa entra pelo retorno de ativo (`ativos especiais` → `URA_FLOW`) e não pelo fluxo de inbound. Os processos de teste da Abertura recebem ativos reais da operação. Antes de testar inbound, contar os ativos e consumir cada um com uma conversa (cada uma abre um ticket a fechar). Caso real em [[testes-roteamento-bp-n1-n2]].
