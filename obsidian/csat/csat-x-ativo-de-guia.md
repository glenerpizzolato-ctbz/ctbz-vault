---
name: csat-x-ativo-de-guia
description: "Resposta do cliente ao ativo de guia (agrupamento) capturada pelo CSAT em aberto: o bot escolhe o CSAT mesmo com ativo de guia mais novo; evidências, volume e caminhos de correção (PRD-183160)"
metadata:
  type: reference
tags:
  - csat
  - whatsapp-ativo
  - agrupamento-guias
jira: PRD-183160
atualizado_em: 2026-12-22
---

# CSAT em aberto x ativo de guia

## Sintoma

Cliente com CSAT (`csat_retorna_atendimento_0`, categoria `WORKER_CSAT`, validade 24h) recebe depois o ativo de guia (`experts_empacotamento_guias_impostosb`, `experts_guia_imposto`, `exp_guias_diag_fatur_01`, categoria `JUMP`, validade até 72h) e clica "Sim, quero receber". O bot responde "Desculpe, não entendi" e segue no CSAT; a resposta vira avaliação (às vezes BAD, com tarefa de tratativa de Experts) e a guia não é entregue naquele momento.

## Por que acontece (confirmado nos tickets 30704467 e 30707033, 15/12/2026)

- O bot main chama `GET bots/whatsapp/mensagem/ativa?fluxo=ESPECIAIS` (sem CNPJ). `WORKER_CSAT` e `JUMP` estão os dois em `CategoriasEspeciais`, então a rota devolve os dois ativos, ordenados por `criado_em DESC` (a guia, mais nova, vem primeiro).
- Mesmo assim o bot fez o `PATCH` com o id do CSAT (log `LogPayloadMensagemAtivaInterceptor ... idMensagemAtiva "6415210"`). A escolha do CSAT é da Ultimate (fluxo de init do `[prod] ctbz wpp main`), não do `atendimento-zendesk`: a "tratativa para a guia sobrepor o CSAT" citada no card não existe no backend (nada desabilita o CSAT quando sai outro ativo; `habilitado = false` só no PATCH de resposta).
- Só depois de fechar o ticket do CSAT, na mensagem seguinte, o bot pega a guia (`RESPONDIDA` 8 a 11 min depois).

## Volume (16/11 a 16/12/2026, prd, só leitura)

- 401 CSATs respondidos com um ativo de guia mais novo enviado ao mesmo telefone antes da resposta; 298 em 15/12 (rodada do dia 15). Candidatos, não todos indevidos: parte respondeu o CSAT de propósito.
- 129 tiveram a guia respondida depois do CSAT (cliente queria a guia); em 272 a guia nunca foi usada.
- Sources: `HUMAN_EXPERTS` 252, `CSAT_IA_CONCIERGE` 101, demais 48.
- No survey-service, 149 viraram `csat_response`: `problem_solved = NAO` 66, `NAO_GOSTEI` 28, 39 com tarefa de follow-up aberta.
- Método: `mensagem_ativa` (WORKER_CSAT x JUMP com `guia` no template, mesmo `destino`, guia criada depois do CSAT e antes do `RESPONDIDA` dele) + `csat_response` por `active_message_id`. A tabela `tickets` não aguenta filtro por tag/comentário (timeout).

## Caminhos de correção

Documentados na ACR (comentário 30964764 do PRD-183160, 17/12/2026). Prioridade definida pelo Glener:

- **1º: flag no envio de ativo** (`atendimento-zendesk`, `ValidarWhatsappAtivoService`): validar se o telefone tem ativo `habilitado` dentro da validade e aplicar a ação da flag (cancelar o anterior, adiar o novo ou cancelar o novo; a decidir com produto). Hoje o envio só barra ticket aberto (`ClienteEmAtendimentoException`); nada olha ativo pendente, e o agrupamento também não checa.
- Ultimate: no ESPECIAIS, usar o ativo mais recente (índice 0) em vez de priorizar `WORKER_CSAT`; ou tratar o texto do botão da guia no CSAT.
- `atendimento-zendesk`: ao enviar um ativo para o telefone, desabilitar os `WORKER_CSAT` habilitados dele (o CSAT "expira"), ou a rota devolver só o mais recente no ESPECIAIS.
- Agrupamento: não enviar ativo de guia com CSAT em aberto (adiar), regra a documentar para o atendimento.

## Propostas de correção genérica (18/12/2026)

Artefato [[prioridade-entre-ativos]]: a ideia de endpoint + regra "CSAT e JUMP" na Ultimate foi validada; recomendada a prioridade no `atendimento-zendesk` (GET ordenado por prioridade, perdedores com status próprio no PATCH do vencedor, sem `RESPONDIDA` nem comentário privado). Demanda no BahCode: "[ultimate] Prioridade do agrupamento sobre CSAT".

## Fluxo conferido na Ultimate (22/12/2026)

Decisão do Glener: não alterar o envio (o empacotamento de guias é a prioridade nº 1); ajustar só a Ultimate. Sugestão em [[ajuste-csat-x-guias]].

- `Outbound Especiais` (`6ad8cb86a4ab580bf5d802c9`, última versão de 21/10) testa um contador por categoria, nesta ordem: CSAT, INBOUND, ATIVOS_WORKFLOW, JUMP, ATIVACAO_MIGRACAO, CSA, REPRESENTANTES, FLOW. O primeiro >= 1 vence, sem olhar data nem mensagem.
- A integração `[atnd-zd] GET | ativos especiais | Exp` (`6706bbcb91d67154f9cddc49`) já grava `ativosEspeciaisTotal` (`meta.total`), `ativosEspeciaisCategoria` (categoria do mais recente), os contadores por categoria e `templateAtivoEspecialJump`. Não precisa de endpoint nem contador novo.
- `lastVisitorMessage` já está disponível nesse ponto: os fluxos de CSAT e de Jump a usam logo na entrada.
- Botões: todos os templates de guia usam `Sim, quero receber` / `Não, obrigado`, textos exclusivos deles (conferido em `mensagem_ativa_template`).
- BigQuery, 30 dias: 405 CSATs respondidos com guia mais nova aberta, 434 com guia mais antiga aberta (priorizar a guia sempre quebraria estes); 85 respostas a Ativos Workflow com guia aberta; 53% das respostas com mais de um especial aberto tinham 3 ou mais.
- A contagem por self-join em `mensagem_ativa` no banco de prd derrubou o proxy: usar o BigQuery (1,2 GB).
