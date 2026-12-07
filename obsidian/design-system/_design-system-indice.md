---
name: design-system-indice
description: "Índice do Design System da CTBZ: tokens (Sentinela), padrão visual das telas, MCP Flow Design e docs no Outline"
metadata:
  type: reference
tags:
  - design-system-indice
---

# Design System

Tudo sobre o Design System da Contabilizei: o que existe, onde está a fonte da verdade e como o Claude acessa.

Há três coisas diferentes chamadas de "design system": o pacote de tokens (Sentinela), os componentes Vue documentados no Outline e acessados pelo MCP Flow Design, e o artifact "Contabilizei Design System" da organização, que é de marca e decks e não serve para tela de produto.

- [[flow-design|Flow Design (MCP)]] — caminho oficial para o Claude montar tela com os componentes do DS e entregar como MR; como conectar (`/mcp`), conferir e usar; não atende React para navegador (diagnóstico de 2026-11-30)
- [[outline-design-system-ctbz|Docs no Outline]] — coleção "Design System CTBZ" (props de cada componente Vue), levantamento de componentes do APP e guia do Flow Design; como ler o Outline pela API no Chrome
- [[sentinela-foundations-design-system|Sentinela Foundations (tokens)]] — pacote só de tokens, nomes reais dos tokens, Tailwind travado nos tokens e diferença para o artifact de marca
- [[padrao-visual-telas-produto|Padrão visual das telas de produto]] — botão em cápsula, paleta `--c-*`, cartão e cabeçalhos; referências no zendeskapp-whatsapp-ativo e no atendimento-canais-admin

Aplicação: [[telas-e-design-system]] (zendeskapp-warnings-and-messages, React, DS aplicado à mão).
- [[toggle-de-tema]] — padrão do toggle claro/escuro (ThemeToggle do atendimento-canais-admin): Sol/Lua, selo "Ativo", header fixo à direita; vale para artefatos
