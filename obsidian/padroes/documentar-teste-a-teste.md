---
name: documentar-teste-a-teste
description: "Em rodadas de teste (e2e, bot, fluxo), documentar cada cenário logo depois de executá-lo — resultado, evidência e checkbox no Jira — antes de passar ao próximo; nunca rodar vários e documentar tudo no fim"
metadata:
  type: feedback
tags:
  - padroes
  - testes
criado_em: 2026-12-15
---

# Documentar teste a teste

Pedido do Glener em 2026-12-15 (testes do PRD-182915).

**Regra:** numa rodada de testes, o ciclo é **um cenário → documenta → próximo cenário**. Assim que um cenário termina:

1. Registrar o resultado (✅/❌, o que o bot/sistema fez, ids de ticket/conversa) na sub-task de testes do Jira: comentário com a evidência e o checkbox do cenário marcado na descrição.
2. Atualizar a nota de testes no vault (`tests/itens/…`) com o resultado do cenário.
3. Só então preparar e rodar o próximo.

**Por quê:** se a sessão cair, o contexto acabar ou um cenário quebrar no meio, o que já foi testado está registrado; e o usuário acompanha o andamento em tempo real, em vez de receber tudo no fim.

**Como aplicar:** não acumular resultados "para documentar depois"; no resumo ao usuário, um cenário por vez também.
