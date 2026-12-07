---
name: ordem-da-corrente-de-mrs
description: "Numa corrente de MRs (branch chaining), task, parte, número do MR e ordem de merge andam juntos em ordem crescente: task 1 = MR 1 = menor número"
metadata:
  type: feedback
tags:
  - gitlab
  - mr
  - bahcode
atualizado_em: 2026-12-07
---

# Ordem da corrente de MRs

Quando uma implementação vira vários MRs encadeados (branch chaining), a numeração anda junta e crescente: **task 1 = parte 1/N = MR de menor número = primeiro a mergear**, task 2 = parte 2/N = o próximo número, e assim por diante. Ex. ideal: task 1 !298, task 2 !299, task 3 !300, task 4 !301.

- Abrir os MRs um de cada vez, do primeiro ao último, para o GitLab numerar na ordem.
- No BahCode, a task 1 é a branch em uso na worktree (o app lê o HEAD). Depois de abrir a corrente, `git switch` da worktree para a branch do MR 1 e registrar do 2º ao último com `bahcode extra-mr … --base <MR anterior> --branch <branch>`, sem `mr-base`.
- Nas features e sub-tasks, a mesma lógica: a task de número menor é a parte que vem antes na implementação.

**Why:** no PRD-180705 (atendimento-zendesk), a skill `/mr` deixou a branch da worktree como o último MR, como o pedido do BahCode mandava, e as tasks ficaram fora de ordem: task 2 = !298, task 3 = !299, task 4 = !300 e task 1 = !301. O usuário pediu: "É super importante durante nossas implementações ficarmos atentos as ordens na ordem crescente".

**How to apply:** regra no passo 2 da skill `mr` (`~/ctbz-vault/skills/gitlab/mr/SKILL.md`, seção *Ordem da corrente*), que vale sobre o texto do pedido do BahCode; também nas skills `create-mr`, `create-task`, `create-feature` e `create-feature-from-next` (`~/dotfiles/docs/ai/skills/ide-bahcode/`). Para corrigir uma corrente fora de ordem: `git switch` para a branch do MR 1, `bahcode.py task-rm` das tasks a mais, `bahcode.py task <feature> <ws> --mr … --base … --branch …` do 2º ao último e tirar o `needs[<ws>]` (base da task 1) do inventário. O texto do `/mr` do app (`ide-bahcode/src/feature.rs`, trecho "A branch desta worktree fica como o último MR da corrente") ainda manda o contrário.

Relacionada: [[mr-pequeno-nao-dividir]].
