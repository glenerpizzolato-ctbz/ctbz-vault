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

## Conferência contra o DS (2026-11-30)

Branch `feat/PRD-179460` (até `9749283`) conferida contra [[padrao-visual-telas-produto]] e [[sentinela-foundations-design-system]]:

- **Conforme:** nenhuma cor em hex ou arbitrária nas telas; todas as classes usadas geram CSS no build (conferido cruzando as classes dos `.tsx` com o CSS do `pnpm build`); botão em cápsula de 40 px, campo de 40 px com canto de 4 px, cartão de 16 px com `shadow-card`, etiqueta de 11 px em negrito.
- **Desvios achados:** `Button variant="link" size="sm"` sai com 34 px de altura e `px-4`, porque o `size` vem depois do `variant` no cva e o tailwind-merge mantém o último (`h-auto px-0` perde); o mesmo faz o `ghost` ficar com `px-5` em vez de `px-3`. O link fica sublinhado sempre, e o `.link` do whatsapp-ativo só sublinha no hover. O cabeçalho da `TabelaMensagens` mistura 11 px em caixa alta (colunas ordenáveis) com 12 px normal ("Destinatários"), e a tabela de recusados do upload repete o 12 px. Os `<select>` nativos da regra não têm o chevron nem o `appearance: none` do `.select-wrap`. O estilo de "controle" está copiado em 6 lugares e já divergiu (foco sem `border-ring` nos gatilhos, texto em `heading` no select). Os títulos de seção usam 18 px em navy, e o padrão usa o `.sec-title` (12 px, caixa alta, slate-700). Os modais usam overlay preto a 50% e título de 18 px, e o `.wa-modal` usa overlay navy a 35%, título de 20 px e cabeçalho e rodapé com divisória.
- Da paleta `--c-*`, só `#002868` (`--colors-primitive-blue900`) e `#ffffff` existem como token no Sentinela 0.1.6. O azul de ação do padrão (`#0033b7`) é diferente do `interaction` do Sentinela (`#0e53c0`).

### Correções (2026-11-30)

Todos os desvios acima foram corrigidos numa corrente de MRs sobre o MR das telas (!5, `feat/PRD-179460`, sub-task PRD-179411):

- !6 `fix/PRD-179460-2-ds-primitivas` (PRD-180214): `compoundVariants` no `Button` (link `h-auto px-0`, ghost `px-3`, teste em `button.spec.tsx`), modais e painel lateral no padrão do `.wa-modal` (com `DialogBody`) e ação do aviso em cápsula.
- !7 `fix/PRD-179460-3-ds-campos` (PRD-180215): `src/components/ui/control.ts` (`controlClasses` e `controlBoxClasses`), a fonte única do campo, e o `NativeSelect` com chevron. **Campo novo usa esses estilos, nunca uma cópia das classes.**
- !8 `fix/PRD-179460-4-ds-telas` (PRD-180216): tabelas nas primitivas de `ui/table`, títulos de seção no `.sec-title` e cartões de 16 px com sombra.

Armadilha: no cva, o `size` vem depois do `variant` e o tailwind-merge mantém a última classe em conflito; uma variante que precise ignorar o tamanho (link) tem de ir em `compoundVariants`.

## Listas grandes nos seletores (PRD-180303, 01/12/2026)

CNAE (1.332) e Cidade (5.571) vêm inteiros da API. O `SeletorMultiplo` desenha só `MAXIMO_OPCOES_VISIVEIS` (200) por vez, com aviso para usar a busca, e aceita `filtroGrupo` (o "Todas as UFs" da Cidade, sobre o `grupo` de cada opção) e `resumo` na opção (campo fechado com "São Paulo/SP"). As opções de cada critério ficam no cache por sessão `valoresEmCache` (`hooks.ts`), dividido entre a lista (nomes nas regras) e o cadastro.

## Ajustes visuais do relator (PRD-180391, 01/12/2026)

Os 13 pontos do card foram conferidos contra o DS: 12 são viáveis só com tokens e componentes que já existem (textos, larguras, altura de 40 px, cor das bolinhas pelos tons `tone-*`, juntar os cartões com `divider`). A exceção é deixar o placeholder do seletor com a cor de valor preenchido: no DS o placeholder é slate-500, a mesma cor do texto desativado (`.control::placeholder` e `.control:disabled` do whatsapp-ativo), e é isso que diferencia campo vazio de campo preenchido. Só a troca de texto do placeholder é viável. O campo de valores com etiquetas (CNPJ, processo) sai com 42 px porque `min-h-10` com `py-1` e input de `h-8` não contam a borda.

## Ajustes do PRD-180391 e evidências locais (2026-12-01)

Os 13 ajustes visuais/de texto do [[PRD-180391]] (sub-task PRD-180402) saíram em 11 MRs independentes do `master` (!15 a !25), um por item (8+10 e 9+11 juntos). O que ficou no código: largura única `max-w-page` (token `--container-page` no tema), bolinha de criticidade com cor própria, cartão único com divisória, regra nova com `CRITERIO_INICIAL` (Plano do cliente / Grupo de atendimento) e `proximoCriterio` no "Adicionar critério (E)", `placeholder` do catálogo levado ao seletor (o `ph` do protótipo), relação "está na / não está na" nas planilhas e "Escolher arquivo" → nome + "Remover" após o upload.

Evidência local sem Zendesk: `VITE_MOCK_API=true pnpm exec vite --port <porta> --open false` e um script do Playwright em Python (`python3` já tem o pacote e os navegadores em `~/.cache/ms-playwright`) que abre `/iframe.html`, monta a tela e mede o que o item pede (altura, largura, cor computada, texto). Armadilhas: o rodapé fixo do cadastro cobre elementos no fim da tela (esconder com `visibility: hidden` antes do print de elemento) e o popover do seletor leva ~1 s para sumir depois do Aplicar. Os prints foram para os comentários do PRD-180403 pelo fluxo de [[jira-anexar-imagens-comentario]].

A transição da sub-task de Pull Request para "Pronto para teste" (id 191) foi recusada pelo Jira com os MRs ainda abertos.

## Campo de CNPJ / processo no protótipo (conferido em 2026-12-09)

No protótipo do épico (`Cadastro de Avisos e Mensagens - versão final.html`, anexo do [[PRD-164638]]; cópia local em `~/Downloads/`), os critérios "CNPJ" e "Processo de abertura" são um campo de etiquetas (`tagin`) sem lista de sugestões: o usuário digita e o valor vira etiqueta com **Enter**, **vírgula** ou ao **sair do campo** (blur). Aceita vários de uma vez colados, separados por espaço, vírgula ou ponto e vírgula. CNPJ sem 14 dígitos dá "inválido" e o que não existe dá "não encontrado" (erro embaixo do campo); duplicado é ignorado. Backspace com o campo vazio remove a última etiqueta. Placeholder: "Digite o CNPJ e tecle Enter" e, depois do primeiro, "Outro CNPJ".
