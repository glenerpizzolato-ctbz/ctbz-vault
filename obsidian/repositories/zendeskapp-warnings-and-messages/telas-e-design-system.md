---
name: zendeskapp-warnings-and-messages-telas-e-design-system
description: "zendeskapp-warnings-and-messages: como as telas de lista e cadastro foram montadas sobre o DS Sentinela (Tailwind com escalas zeradas, shadcn/Radix do atendimento-canais-admin), a API falsa do pnpm dev e nos testes, as lacunas da API e as armadilhas encontradas (beforeinput, URL stub, Uint8Array, Biome)"
metadata:
  type: reference
tags:
  - zendeskapp-warnings-and-messages
  - design-system
  - sentinela
repositorio: zendeskapp-warnings-and-messages
criado_em: 2026-11-27
---

# Telas e design system

Feito em 2026-11-27 na branch `feat/PRD-179460` ([[PRD-179460]]), com a regra do usuário de usar **obrigatoriamente** o DS da Contabilizei e o `zendeskapp-whatsapp-ativo` e o `atendimento-canais-admin` como exemplos.

## Como o DS é garantido

- Padrão visual dos apps de referência (`zendeskapp-whatsapp-ativo` e telas /emissao e /notificacoes/email do `atendimento-canais-admin`), descrito em [[padrao-visual-telas-produto]]. A primeira versão usou só os tokens do Sentinela e ficou muito diferente desses apps. Foi refeita em 2026-11-27 (commit `fea52b8`) a pedido do usuário.
- Tailwind v4 com o tema em `src/styles/theme.css`, que **zera as escalas padrão** (`--color-*: initial`, o mesmo para raio, sombra, fonte e tamanho de texto) e só registra utilitárias ligadas à paleta `--c-*` e aos tokens do `@contabilizei-private/sentinela-foundations` (Inter, escala de 4 px, raios de 4, 8 e 16 px e cápsula). `bg-red-500` ou `shadow-md` nem geram CSS.
- Nomes semânticos do shadcn (`primary`, `muted`, `border`, `input`, `ring`...) mapeados para a paleta. Há também `canvas` (fundo `#edf1f6` do iframe), `heading` (navy-900), `selected`, `divider`, `input-hover`, `placeholder` e as sombras `shadow-card`, `shadow-raised` e `shadow-pop`.
- Componentes:
  - botão em cápsula (`rounded-full`); o secundário é o `outline`, com contorno de 2 px por dentro;
  - campo com canto de 4 px (`rounded-xs`) e cartão `rounded-lg shadow-card`;
  - etiqueta em cápsula de 11 px;
  - tabela com cabeçalho em caixa alta e escolhas (Para quem, Criticidade) em cápsula;
  - cabeçalho do app (`src/app/CabecalhoApp.tsx`) com a marca da Contabilizei copiada do whatsapp-ativo.
- O status Vencida usa o tom de alerta (`#b26b00`), porque a paleta não tem laranja.
- Primitivas shadcn/Radix em `src/components/ui/` copiadas do admin, sem `dark:`. Ficam fora da cobertura e do Sonar (`src/components/ui/**`).

## Estrutura

- `src/features/mensagens/`: `types.ts` (contrato da API), `api.ts`, `catalogo.ts` (critérios), `conteudo.ts` (Markdown restrito com as mesmas regex da API), `datas.ts` (Brasília), `regras.ts`, `hooks.ts` (alcance com debounce, nomes de grupos/guardiões), `lista/`, `cadastro/`, `componentes/` (etiquetas, seletor múltiplo com busca, Selecionar todos, Limpar e Aplicar).
- Navegação por estado no `App.tsx` (lista ou cadastro), sem router.
- Modelo da planilha: `.xlsx` montado à mão (ZIP sem compressão com 5 partes) em `cadastro/planilha.ts`; conferido com a SheetJS 0.18.5 do `atendimento-zendesk`, que lê `[["CNPJ"],...]` como a API.

## API falsa

`src/dev/fake-api.ts` responde em memória às rotas do app com mensagens do protótipo do épico. Liga com `VITE_MOCK_API=true` no `pnpm dev` e é usada nos testes de tela por `src/test/render.tsx` (`renderComApp`, atraso zero e estado reiniciado por teste). Só em desenvolvimento.

## Lacunas da API (PRD-179459) que a tela contorna

- Natureza jurídica e Cidade não têm rota de valores: entram como código digitado (4 dígitos da Receita, 7 do IBGE).
- CNAE vem só com o código, sem descrição.
- A lista não traz o alcance de cada mensagem nem ordena por Destinatários: a tela chama `POST /alcance` por linha e a coluna não é ordenável.
- RN14 (pelo menos 1 destinatário) não é conferida no servidor ao salvar: a tela bloqueia pelo alcance total.
- Certificadora fica fora do catálogo até o [[PRD-179805]].

## Armadilhas

- O `onBeforeInput` do React vem de `textInput`/`keypress`, sem `inputType`: para bloquear o 501º caractere, ouvir o `beforeinput` nativo com `addEventListener`.
- `vi.stubGlobal('URL', { ...URL, ... })` troca a classe por um objeto e quebra `new URL()` nos testes seguintes se o teste falhar antes do `unstub`: usar `vi.spyOn(URL, 'createObjectURL')` e `vi.restoreAllMocks()` no `afterEach`.
- `fireEvent.change(input, { target: { files } })` cria `files` como propriedade própria do input; um `user.upload` depois disso não troca o arquivo. Usar um método só por teste. `applyAccept` é opção do `userEvent.setup`, não do `upload`.
- `new Blob([uint8])` não compila no TS 5.7+ com `Uint8Array<ArrayBufferLike>`: criar com `new Uint8Array(new ArrayBuffer(n))` e tipar o retorno como `Uint8Array<ArrayBuffer>`.
- Biome 2.6 não lê `@theme`/`@plugin` sem `css.parser.tailwindDirectives: true` no `biome.jsonc`; também barra componentes definidos dentro de função (o `calendar.tsx` do shadcn) e `role="radiogroup"` em `div`.
- `toast.dismiss()` no `afterEach`: o Sonner guarda os avisos no módulo e eles vazam entre testes.
- O `input type="time"` mostra 12h ou 24h conforme o idioma do navegador.

Relacionadas: [[_design-system-indice|Design System]], [[sentinela-foundations-design-system]], [[stack-e-execucao-local]].

## Flow Design (2026-11-30)

O MCP Flow Design não atende este repositório: o diagnóstico recusa por ser React para navegador. Aqui o DS continua sendo aplicado à mão (tokens do Sentinela + padrão visual do whatsapp-ativo), ver [[flow-design]] e [[_design-system-indice|Design System]].
