---
name: toggle-de-tema
description: "Padrão do toggle claro/escuro (ThemeToggle do atendimento-canais-admin): Sol 'Claro' e Lua 'Escuro' num fieldset, selo 'Ativo', no header fixo à direita; vale também para artefatos"
metadata:
  type: feedback
tags:
  - design-system
  - dark-mode
---

# Toggle de tema claro/escuro

O padrão é o `src/components/ThemeToggle.tsx` do `atendimento-canais-admin`, que fica à direita do header fixo (`AppNav`).

- Um `fieldset` (legenda só para leitor de tela) com borda suave, fundo `muted` translúcido, raio de 12 px e 4 px de respiro.
- Dois botões de no mínimo 80 px: ícone Sol (lucide `Sun`) com "Claro" e Lua (`Moon`) com "Escuro". O botão ativo ganha fundo `background`, borda e anel na cor `primary`, ícone em `primary` e o selo "Ativo" (pílula `primary`, 10 px).
- A escolha fica em `localStorage` (chave `theme`) e é aplicada em `data-theme`, na classe `dark` e em `color-scheme` do `html`.
- Cor `primary` do DS (`@contabilizei-private/ds-tokens`): blue500 `#2c85ff`; o anel de interação no escuro é o blue400 `#4d9aff`. Num artefato sem os tokens, usar `#0e53c0` no claro e `#4d9aff` no escuro.

**Why:** em 07/12/2026, no artefato do PRD-180706, o usuário pediu o toggle no topo da página (header fixo, à direita) e indicou o do atendimento-canais-admin como padrão do design system.

**How to apply:** artefato ou front com tema claro e escuro leva esse toggle no header fixo à direita, não no meio da página. O artefato pode seguir o tema do Claude/sistema até a pessoa escolher. Exemplo: https://claude.ai/artifact/ELJ3TuTvD87gj5RtpH9TTA ([[plano-front-avisos-pendencias]]).
