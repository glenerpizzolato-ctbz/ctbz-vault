---
name: padrao-visual-telas-produto
description: "Padrão visual de fato das telas de produto web da CTBZ (botão em cápsula, paleta --c-* navy/slate, cartão de 16 px com sombra), que vai além dos tokens do Sentinela; referências no zendeskapp-whatsapp-ativo e no atendimento-canais-admin"
metadata:
  type: reference
tags:
  - design-system
---

# Padrão visual das telas de produto (corrigido em 2026-11-27)


Só os tokens do pacote **não bastam** para a tela ficar com cara de Contabilizei. Os apps de referência seguem um padrão visual comum, que veio de um "Claude Design handoff" (`colors_and_type.css` + `app.css`). Esse handoff não está em nenhum repositório nem no artifact padrão da organização:

- `zendeskapp-whatsapp-ativo`, `src/design-system.css` (commit `570b722`, jun/2026). É a versão mais completa, com cabeçalho, abas, cartão, campo, botão, etiqueta, tabela, paginação, aviso e área de upload.
- `atendimento-canais-admin`, paleta `--c-*` em `src/styles.css` e composições em `src/routes/notificacoes/email/-emailTokens.ts`. Vale para as telas /emissao e /notificacoes/email; o `Button` do shadcn do admin continua com 6 px e não segue o padrão.

O padrão, em resumo:

- **Paleta `--c-*`:** navy-900 `#002868` nos títulos, navy-600 `#0033b7` na ação principal e nos links, slate-900 `#30455c` no texto, slate-700 `#5f748b` no texto secundário e slate-300 `#d9e8f8` nas bordas.
- **Formas:** botão em **cápsula** de 40 px, Inter semibold 14 px. O artifact de marca chama a cápsula de "a marca registrada" da Contabilizei. Cartão de 16 px com borda slate-300 e sombra suave em navy (`0 1px 2px rgba(11,31,77,.1)`), campo de 40 px com canto de 4 px, etiqueta em cápsula de 11 px em negrito.
- **Cabeçalhos:** tabela com cabeçalho em caixa alta de 11 px. Cabeçalho do app com a marca "C" da Contabilizei em navy, nome em 20 px negrito e subtítulo.

Para tela nova, seguir esse padrão (nos tokens do Sentinela quando o valor existir) e não só os tokens. O artifact "Contabilizei Design System" (padrão da organização) é o de marca e slides, com Lato, e não traz esse padrão de app. Exemplo aplicado: `zendeskapp-warnings-and-messages` ([[telas-e-design-system]]).

Tokens: [[sentinela-foundations-design-system]].
