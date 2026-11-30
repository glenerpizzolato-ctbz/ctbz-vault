---
name: sentinela-foundations-design-system
description: "Pacote de tokens @contabilizei-private/sentinela-foundations (sem componentes): onde é usado, nomes reais dos tokens (feedback, hover, espaçamento, fonte, raio), como travar o Tailwind nos tokens e a diferença para o artifact de marca"
metadata:
  type: reference
tags:
  - design-system
  - sentinela
---

# Sentinela Foundations — tokens do Design System

Existem duas coisas chamadas "design system" e só uma serve para tela de produto:

- **`@contabilizei-private/sentinela-foundations`** (npm privado, v0.1.6 em 2026-11): é a fonte da verdade para UI. Traz **só tokens** (Style Dictionary) e ícones, sem componentes: `dist/styles/css/tokens.css`, `tokens.dark.css`, SCSS, JS e React Native. Não há spec de botão, select, tabela ou badge; o componente é montado no app com os tokens. Usado no `zendeskapp-warnings-and-messages` (`src/main.tsx`); o `front-admin` tem cópia vendorizada (v0.1.2) em `src/design-system/ds-tokens.css` (ver `docs/DESIGN-SYSTEM.md` dele).
- **Artifact "Contabilizei Design System"** (https://claude.ai/artifact/AgwNxA4eq2pRT1EkN7DwgH, padrão da organização no Claude): veio de decks (Slides, Agenda, KPI, Cover, Pill/Tag de slide). As cores de status dele (`green-500 #68B447`, `red-500 #CC3C3C`…) são "só para gauges e deltas", não para UI. É o que o Claude usa em Slides/Design, não serve para validar tela de produto.

## Armadilhas dos nomes de token

- Feedback não tem `--colors-global-feedback-error` nem `-soft`: a rampa é `--colors-global-feedback-{success|error|warning}-{tipo}100…900`. Para UI, usar os semânticos: `--colors-semantic-text-color-text-{success|error|warning}` (tom 800), `--colors-semantic-foreground-color-foreground-feedback-*` (tom 100, fundo) e `--colors-semantic-outline-color-outline-{success|error|warning}` (tom 400).
- Não existe `--colors-semantic-interaction-color-interaction-hover`; o degrau acima do `interaction` (`blue700 #0e53c0`) é `--colors-global-accent-primary800` (`#093ca3`).
- Espaçamento é `--spacing-dimensions-spacing-{40,80,120,160,200,240,320…}` (= 4, 8, 12, 16, 20, 24, 32px), não `--spacing-8`.
- Fonte: `--typography-font-family-system: Inter`; tamanhos `--typography-font-size-dot-{100,120,140,160,180,200,240…}` (10, 12, 14, 16, 18, 20, 24px), sem 11, 13 ou 15px.
- Raios: `--border-border-radius-border-radius-{xsmall,small,standard}` = 4, 8, 16px.

Aplicação no PRD-179460 (protótipo do épico conferido contra o pacote): [[PRD-179460]].

## Como obrigar o DS num front com Tailwind

No `@theme` do Tailwind v4, zerar as escalas padrão (`--color-*: initial;`, `--radius-*`, `--shadow-*`, `--font-*`, `--text-*`) e registrar só utilitárias ligadas aos tokens (`--color-primary: var(--colors-semantic-background-color-background-brand)` etc.). Assim, cor ou raio fora do DS nem gera CSS. Exemplo completo: `src/styles/theme.css` do `zendeskapp-warnings-and-messages` ([[telas-e-design-system]]). O `@contabilizei-private/ds-tokens` (usado no `atendimento-canais-admin`) é o mesmo DS com o nome antigo: as cores primitivas são iguais.

Os tokens sozinhos não bastam para a tela ficar com cara de Contabilizei: ver [[padrao-visual-telas-produto]]. Para o Claude montar tela com os componentes do DS: [[flow-design]].
