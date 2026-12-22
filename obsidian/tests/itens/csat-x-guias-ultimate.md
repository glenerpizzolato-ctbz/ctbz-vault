---
name: csat-x-guias-ultimate
description: "Plano de teste E2E (prd, telefone de teste) do ajuste CSAT x guias no Outbound Especiais da Ultimate (PRD-184110, sub-task PRD-184113): 8 cenários, preparação dos ativos, conferência e evidências"
metadata:
  type: reference
tags:
  - tests
  - csat
  - agrupamento-guias
dominio:
  - ultimate
  - csat
repositorios:
  - atendimento-zendesk
ambiente: prd
atualizado_em: 2026-12-22
situacao: executado em 2026-12-22, 9 de 9 passaram
---

# CSAT x guias na Ultimate (PRD-184113)

## Resultado (22/12/2026, prd): 9 de 9 passaram

Versão `6b2aa4456233d974d8bd849e` (publicada 13:39, já com `bpm_empacotamento_guias_impostos`). Evidências nos comentários da PRD-184113. O Pointer `6707c384741d4d81cb0803a6` ainda manda só o telefone de teste para ela; os demais seguem na `6ad8cb86a4ab580bf5d802c9`.

Decisão do Glener: ao responder a guia, o CSAT aberto é encerrado junto (RESPONDIDA, sem avaliação).

| # | Ativos abertos | Resposta | Resultado | Ticket |
|---|---|---|---|---|
| C1 | CSAT, depois guia Experts | Sim, quero receber | guias | 30817871 |
| C2 | CSAT, depois guia Experts | Não, obrigado | guias (encerra) | 30817921 |
| C3 | CSAT, depois guia | Sim | CSAT | 30817976 |
| C4 | guia, depois CSAT | Sim | CSAT | 30818026 |
| C5 | CSAT + `aida_default_on_to_on` | Sim, quero receber | CSAT | 30818106 |
| C6 | só CSAT | Sim | CSAT | 30817757 |
| C7 | só guia | Sim, quero receber | guias | 30817789 |
| C7b | guia que sobrou após o CSAT | Não, obrigado | guias (encerra) | 30818070 |
| C8 | CSAT, depois guia BP | Sim, quero receber | guias BP (AIDA) | 30818181 |

Não coberto: gravação da nota do CSAT (o de teste não tem pesquisa real), entrega do PDF (sem grupo de guia) e guia BP com empresa BP.

## Como rodar

1. Conferir que não há ativo aberto no telefone de teste nem ticket em andamento.
2. **Liberar a sessão antes de cada cenário:** mandar "Oi" sem ativos novos e esperar "Seu atendimento anterior já foi finalizado" (1 a 2 min). Sem isso, o primeiro clique é gasto nessa mensagem. Não mandar um segundo "Oi" antes dela: ele abre o menu.
3. Enviar os ativos por `POST https://api.contabilizei.com.br/zendesk/api/v1/whatsapp-ativo/messaging`, header `x-ctbz-api-gateway-token` (variável `DECK_BRUNO_EXPERTS_TO_ATENDIMENTO_ZENDESK_prod` do `.env` do Bruno), `integracao: EXPERTS`, `furaAtendimento: true`, `validadeEmMinutos: 120`. O id no broker é o `pubsubId` da resposta. Esperar `ENTREGUE` antes do seguinte.
4. CSAT de teste: `csat_retorna_atendimento_0`, `WORKER_CSAT`, fila `Pesquisa CSAT [WHATSAPP]`. O bot responde "não conseguimos registrar sua avaliação": é o esperado sem pesquisa real.
5. Conferir `mensagem_ativa.habilitado` e o status dos dois ativos, além do grupo do ticket. Tickets que escalam precisam ser fechados com `zd_fechar_teste.py`; os de CSAT e "Não, obrigado" fecham sozinhos.

**Armadilha:** o `PATCH .../id-message-broker/{id}/desabilitar` volta 400 (página de erro HTML) pelo gateway de prd. Para limpar um ativo, respondê-lo ou deixar expirar.
