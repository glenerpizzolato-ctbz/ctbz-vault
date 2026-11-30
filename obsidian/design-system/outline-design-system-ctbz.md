---
name: outline-design-system-ctbz
description: "Onde estão as docs do Design System CTBZ no Outline (coleção com a doc de cada componente Vue, levantamento de componentes do APP e o guia do Flow Design) e como lê-las pelo Claude"
metadata:
  type: reference
tags:
  - design-system
  - outline
---

# Docs do Design System no Outline

- **Design System CTBZ** (https://outline.ctbz.com.br/doc/design-system-ctbz-Y1kfx21NKc): página-mãe sem texto, com uma sub-página por componente Vue, cada uma com a tabela de props, valores e padrão: Avatar, Badge, Button, Content, CSAT, Divider, Dropdown, EmptyState, InputFileUpload, Link, RadioButton, Select, Tabs, Tag, TextInput e Timeline. Ex: o `Button` tem `variant` (`primary`, `secondary`, `tertiary`), `type` (`brand`, `positive`, `negative`, `white`, `black`), `size` (`standard`, `small`, `large`), `loading`, `disabled`, `label`, `icon` e `to` (Vue Router).
- **componentes do Design System** (https://outline.ctbz.com.br/doc/componentes-do-design-system-YFrhgMSQ9T): levantamento de telas do APP (Figma) contra o DS, elemento por elemento, com a situação (existe, parcial, não existe), o componente (`Screen`, `CardAction`, `Tag` etc.) e o que fazer.
- **Flow Design — comece aqui** (https://outline.ctbz.com.br/doc/flow-design-h721xQwmsg): guia de preparação, conexão e uso do MCP. Resumo em [[flow-design]].

## Como ler pelo Claude

O Outline fica atrás do SSO, então o web-fetch não funciona. Pelo Chrome (claude-in-chrome) logado, abrir qualquer página do Outline e chamar a API do próprio site no contexto da página: `POST /api/documents.info` com `{id: "<slug-da-url>"}` devolve o Markdown em `data.text`, `POST /api/documents.search` com `{query}` busca e `POST /api/documents.list` com `{parentDocumentId}` lista as sub-páginas. Saídas com URL com query string são bloqueadas pela extensão; trocar as URLs por um marcador antes de exibir e ler em pedaços de ~1500 caracteres.
