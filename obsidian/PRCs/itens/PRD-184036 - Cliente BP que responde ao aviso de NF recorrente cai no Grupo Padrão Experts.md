---
name: prc-bp-retorno-nf-recorrente-cai-experts
description: "PRC — cliente BP que responde ao WhatsApp ativo de NF recorrente (nf_recorrente_unica_1/multipla_1) cai no Experts - Grupo Padrão: o experts-nfs envia o aviso com integração, squad e fila de Experts fixos, sem olhar o plano"
metadata:
  type: reference
tags:
  - prc
  - whatsapp
  - mensagem-ativa
canal:
  - wpp
dominio:
  - atendimento
sistemas:
  - experts-nfs
  - atendimento-zendesk
  - ultimate
  - zendesk
acr: "[[PRD-184036]]"
ocorrencias:
  - PRC-157812
qtd_ocorrencias: 1
ultima_ocorrencia: 2026-12-16
conferido_em: 2026-12-22
---

# Cliente BP que responde ao aviso de NF recorrente cai no Grupo Padrão Experts

## Sintoma

Ticket de WhatsApp de cliente BP (ex: Avançado) nasce em `Experts - Grupo Padrão [WHATSAPP] [Experts]`, com as tags `sys_retorno_ativo`, `sys_template_ativo:nf_recorrente_unica_1` (ou `multipla_1`) e `sys_grupo_faturamento_exp`.

## Causa

- `NotaRecorrenteAcknowledgeService.sendWhatsappMessage` (`experts-nfs`, `src/modules/internal/nota-recorrente/services/acknowledge.service.ts`) publica o aviso com `integracao: EXPERTS`, `squad: EXPERTS` e `fila: Faturamento [WHATSAPP]` fixos.
- O suporte a BP na NF recorrente (commit `28652304`, 24/06/2026) criou `nota_recorrente.is_bp`, mas só o usou no transbordo da nota não emitida (`tratarNotaNaoEmitida`). O aviso da nota emitida ficou como era quando só havia Experts.
- No retorno, o bot encontra o ativo em `fluxo=EXPERTS` antes de identificar a empresa e não checa plano ([[retorno-ativo-plano-sem-whatsapp]]).
- No Zendesk, o gatilho `15426863472412` (Faturamento Experts) exclui planos BP, então o ticket fica no Grupo Padrão; o `26101507142940` (tickets presos), sem condição de plano, leva para Assessores/Hubs (análise do comentário de 18/12 no chamado).
- BP receber o aviso é esperado: a recorrência vale para BP. O erro é o roteamento, não o público.

## Impacto

Avisos enviados a recorrências BP (`nota_recorrente_execution`): 6 em julho, 9 em agosto, 20 em setembro, 232 em outubro, 154 em novembro e 395 (374 empresas) em dezembro até o dia 21, já acima dos 353 de Experts. São avisos enviados, não tickets errados: só cai errado quem responde pelo ativo.

## Como confirmar

1. `prd_crm_atendimento_zendesk`: tags e `organization_plano` do ticket; o id da tag `id_mensagem_ativa:<id>` em `mensagem_ativa` (`integracao`, `categoria`, `autor`).
2. `prd_experts_experts_nfs`: `nota_recorrente.is_bp` pelo CNPJ.

Contar tickets por tag em `tickets` estoura o timeout, mesmo com faixa de id.

## Correção (em produção desde 2026-12-22, 15:50 BRT)

Demanda de produto [[PRD-184038]], gerada pela ACR [[PRD-184036]] (classificada como melhoria, não defeito).

No `sendWhatsappMessage`, quando `isClienteBP(empresa)`: `integracao: CORE`, `categoria: INBOUND`, `fila: AIDA Geral [WhatsApp] [BP]`. É a combinação que o link-ativo do `atendimento-zendesk` já usa para não Experts (`link-ativo/helpers/roteamento.ts`), e o bot escala direto para esse grupo. O tipo `SendWhatsappMessage.integracao` hoje só aceita `'EXPERTS'`. Efeito: o aviso BP deixa de ter a categoria `NFS_RECORRENTES`.

Validada na thread de PRCs em 2026-12-21: de acordo com a troca da fila; os outros avisos do `experts-nfs` com a mesma fila fixa não chegam a BP. Falta achar quem usa `NFS_RECORRENTES` em relatório antes do deploy. O PRC só fecha depois da correção em produção.

## Encerramento

PRC-157812 fechado em 2026-12-22 (`Solved`, 121) após o deploy do `experts-nfs` 1.0.402 (MR !361) e do teste de retorno em prd (ticket caiu em `AIDA Geral [WhatsApp] [BP]`). Campos: N3 `Experts - CRM / WhatsApp - Comportamento não esperado` (`39474`/`41165`), Devido (`22182`), Grau Alto - Impactou Operação (`20700`), Tipo Suporte a operação (`18048`), Funcionalidade Atendimento - WhatsApp (`28568`), Produto `Zendesk / WhatsApp Ativo` (`55794`/`55822`), Resolução Subir código (`17923`), Ofensor `experts-nfs`.

Avisos enviados antes do deploy seguem na fila antiga por até 24 h. Novo chamado com aviso posterior a 2026-12-22 15:50 é regressão: conferir `integracao`, `categoria` e `nome_grupo` em `mensagem_ativa`.
