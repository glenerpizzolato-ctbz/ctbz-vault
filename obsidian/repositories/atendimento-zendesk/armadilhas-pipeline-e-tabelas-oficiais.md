---
name: armadilhas-pipeline-e-tabelas-oficiais
description: Armadilhas do atendimento-zendesk - teste com mês fixo que quebra a pipeline com o tempo e códigos legados de natureza jurídica com nome repetido
metadata:
  type: reference
tags: [atendimento-zendesk, ci, natureza-juridica]
---

# Armadilhas: pipeline com data fixa e natureza jurídica legada

## Teste com mês fixo quebra o job `test`

Em 2026-12-01 o job `test` passou a falhar em `src/domain/empresas/inativacao/services/processar-consulta-jira.service.spec.ts` (`deve marcar ticket FUTURO ...`: esperado `FUTURO`, recebido `INVALIDO`). O teste usava `customfield_15642: '2026-12'` como "mês futuro", que virou o mês corrente. Corrigido no !274 (commit `test(inativacao)`) com `${new Date().getFullYear() + 1}-12`. Ao ver falha "do nada" num spec sem relação com o MR, procurar datas fixas que viraram passado.

O log do job `test` passa de 4 MB e é cortado; buscar `FAIL ` e depois `● .* ›` no trace (`glab ci trace <job>`).

## Natureza jurídica: pares com o mesmo nome

A tabela da Receita/CONCLA (`tabelas/naturezas-juridicas.dados.ts`, Avisos e Mensagens) tem três pares com o mesmo nome: 2070/2076, 3130/3131, 4080/4081. O código atual é o que fecha o dígito verificador da CONCLA (3 primeiros dígitos, pesos 4-3-2, módulo 11; resto < 2 → 0, senão 11 - resto): **2070, 3131, 4081**. Os legados (2076, 3130, 4080) ficam na tabela para valores já gravados e o rótulo ganha "(código antigo)" (`NATUREZAS_CODIGO_ANTIGO` em `tabelas/index.ts`).
