---
name: dark-mode-em-apps
description: "Dark mode em apps Zendesk (ZAF + Garden v9): o tema vem do Zendesk (colorScheme), não de um toggle do app; ThemeProvider com colors.base e CSS sem cor fixa"
metadata:
  type: reference
tags:
  - zendesk-apps
  - garden
  - dark-mode
---

# Dark mode em apps Zendesk

- O Agent Workspace tem dark mode próprio (o agente escolhe no perfil). O app **segue o tema do Zendesk** em vez de ter um toggle próprio, senão a barra lateral fica num tema e o app no outro.
- Ler o tema: query param do iframe antes do ZAF iniciar, ou `client.get('colorScheme')` (`'light' | 'dark'`) e o evento `colorScheme.changed`. Um post antigo da comunidade cita `theme`/`theme.changed`; conferir o nome no app real antes de confiar.
- Garden v9 tem dark mode nativo: `ThemeProvider theme={{ ...DEFAULT_THEME, colors: { ...DEFAULT_THEME.colors, base: scheme } }}` e os componentes trocam sozinhos.
- O que quebra: cor fixa em CSS (`#fff`, `--grey-*`) ou em TSX. Trocar por tokens do tema (`getColor` / variáveis por `base`) para o fundo e o texto acompanharem.
- Há relatos (comunidade, ago/2025) de app que seguiu a doc e continuou claro: testar no Zendesk com o dark mode ligado.
- Docs: https://developer.zendesk.com/documentation/apps/app-developer-guide/dark-mode/ e https://support.zendesk.com/hc/en-us/articles/9257152764570

Caso visto: `zendeskapp-dados-basicos-cliente` (MR !14, 07/12/2026) usa Garden 9.15 com `customTheme = DEFAULT_THEME` (sempre claro), 11 cores fixas em `global.css` e hex em `Etiqueta.tsx` e `SaudeCliente.tsx`.
