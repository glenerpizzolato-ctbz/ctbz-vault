---
name: 2026-11-30-gasto-ia-por-funcionalidade
description: "Gasto com IA por funcionalidade no BahCode: MRs meus e dos colegas, features, abas e Claude interativo, com o custo das chamadas que ficavam fora do total"
metadata:
  type: project
tags:
  - performance
titulo: "Gasto com IA por funcionalidade (MRs, features, abas)"
data: 2026-11-30
periodo: 2026QD3
categorias:
  - ia
  - qualidade
impacto: medio
fontes:
  - "[[2026-11-04-auto-approve-mrs]]"
  - "[[2026-11-06-nexts-fila-priorizada]]"
---

# Gasto com IA por funcionalidade (MRs, features, abas)

- **Período:** 2026QD3 · **Categorias:** ia, qualidade · **Impacto:** medio

## Contexto

O BahCode mostrava o gasto com o Claude Code só como um total da IDE inteira. Não dava para saber quanto custava a revisão automática dos MRs do time, cada feature ou as varreduras das abas (Nexts, Opportunities, Attention), nem decidir onde valia cortar ou trocar de modelo. Além disso, as execuções nos MRs rodam sem transcript e ficavam fora do total.

## O que fiz

Dividi o gasto por categoria: a pasta de cada sessão diz de onde ela veio (worktree de MR, de feature, conversa de uma aba, repositório), e o resultado de cada chamada headless do Claude vai para um livro-razão com a aba e a execução do MR que a fez, sem contar duas vezes. O gráfico empilha as famílias (MRs meus em azul forte, dos colegas em azul claro, features, abas, Claude interativo), com paleta validada para daltonismo. Clicar numa família abre os itens dela (tipo de execução, feature, aba) e os MRs que mais gastaram.

## Resultado

O histórico ainda com transcript foi reclassificado sozinho: nos últimos 7 dias, US$ 439 em features (a maior, US$ 119 numa só), US$ 371 em Claude interativo e US$ 12 nas abas. O custo das execuções nos MRs, que não entrava no total, passou a ser contado e separado entre os meus MRs e os dos colegas.

Em 2026-12-01, cada aba virou categoria própria (Attention, Opportunities, Nexts, PRCs, com cada conversa como item) e o Claude rodado no terminal de uma feature fora da worktree dela passou a contar na feature, pelo registro de sessões do hook `SessionStart` e por um vigia dos Claudes vivos.

## Evidências

- Commits `2df5a25`, `c73a1d4`, `bdb53fd` e `82ec54d` do ide-bahcode (`feat(spend)`)
- Nota do repositório: `repositories/ide-bahcode/gasto-claude.md` (vault pessoal)
