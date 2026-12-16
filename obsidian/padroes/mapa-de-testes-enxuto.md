---
name: mapa-de-testes-enxuto
description: "Ao montar o mapa/plano de testes de uma alteração, cobrir só o que mudou (os pontos alterados e os caminhos que passam por eles) e alguns casos de regressão representativos; não tentar mapear todos os sub-caminhos do fluxo. O que sobrar entra como extra, no fim da lista"
metadata:
  type: feedback
tags:
  - padroes
  - testes
criado_em: 2026-12-16
---

# Mapa de testes enxuto

Pedido do Glener em 2026-12-16 (testes do PRD-182915, na sub-task PRD-182922).

**Regra:** o mapa de testes de uma alteração cobre:

1. **Correção:** os pontos que foram alterados (nó, condição, rota, regra) e os caminhos que passam por eles, um cenário por variação que importa (ex: cada motivo de inatividade, 1 x 2+ empresas).
2. **Regressão:** alguns casos representativos dos caminhos vizinhos que poderiam ser afetados. Não todos: fluxos como o bot da Ultimate têm muitos sub-caminhos, e mapear tudo gera dezenas de cenários que custam massa e tempo e não aumentam a confiança.
3. **Extras:** cenários raros ou que dependem de massa difícil (plano específico, processo de abertura, CSAT, fora do horário) só entram como extras, no fim da lista de cada seção, sem bloquear a entrega.

**Por quê:** no PRD-182915 (uma condição nova no Auth e um atalho no Cliente Inativo) o primeiro mapa tinha 25 cenários; os de correção e uns 7 de regressão já davam a cobertura, e o resto virou extra.

**Como aplicar:** antes de listar cenários, listar o que mudou e só depois derivar os testes. Se a lista passar de ~10–12 cenários para uma mudança simples, cortar ou mover para extras. Combina com [[documentar-teste-a-teste]].
