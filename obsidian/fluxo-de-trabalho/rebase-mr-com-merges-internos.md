---
name: rebase-mr-com-merges-internos
description: "Rebase de MR cuja branch tem merges internos (corrente de MRs já mergeada nela): o botão Rebase do GitLab falha e o rebase local lineariza os merges, repetindo conflitos já resolvidos; como fazer e conferir"
metadata:
  type: reference
tags:
  - fluxo-de-trabalho
  - gitlab
  - git
  - rebase
  - armadilha
criado_em: 2026-12-10
atualizado_em: 2026-12-10
---

# Rebase de MR com merges internos

Quando a branch do MR recebeu merges das partes de uma corrente (ex: `feat/PRD-x-2-telas` e `feat/PRD-x-3-mensagens` mergeadas em `feat/PRD-x`), o MR pode aparecer como `mergeable` e sem conflito, mas o `glab mr rebase` / botão Rebase falha com "Rebase failed: Rebase locally, resolve all conflicts". O GitLab refaz commit a commit, e aí aparecem conflitos que o merge de três vias não mostra.

Como fazer localmente:

1. `git fetch` das duas branches e rodar `git rebase origin/<target>` na worktree que já tem a branch (worktree limpa).
2. Dois tipos de conflito aparecem:
   - **Com a base**: a target já tem a mesma correção (ex: alguém aplicou o mesmo fix nela). Ficar com a versão da base (`git checkout --ours <arquivo>`; no rebase, `ours` é a base) quando os commits seguintes da branch convergem para ela.
   - **Internos da branch**: o rebase lineariza os merges e repete conflitos entre as partes da corrente que já tinham sido resolvidos no merge commit. Resolver igual ao merge original: `git show <merge>:<arquivo>`.
3. **Conferir o resultado**: `git merge-tree --write-tree <sha-antigo-da-branch> origin/<target>` dá a árvore do merge limpo; `git diff <essa-arvore> HEAD` precisa sair vazio. Assim o rebase não perdeu nem inventou nada.
4. Rodar os testes e dar push com `git push --force-with-lease=<branch>:<sha-antigo> origin HEAD:<branch>`.

Primeira vez: MR !21 do [[_zendeskapp-dados-basicos-cliente-indice|zendeskapp-dados-basicos-cliente]] (`feat/PRD-180706` → `feature/PRD-171220-avisos-pendencias-app`), em 2026-12-10.
