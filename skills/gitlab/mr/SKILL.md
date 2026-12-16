---
name: mr
description: Abre (ou atualiza) o Merge Request no GitLab da branch atual pelo glab - confere se os commits da branch condizem com a feature/card (o não commitado é ignorado), dá push e cria o MR com a descrição da feature, o card do Jira, o work-item (Closes) e o branch chaining, põe como revisores as pessoas que o usuário segue no GitLab (lista fixa) e move a sub-task do Jira para Pull Request; quando os commits formam mais de uma parte, divide sem perguntar em MRs pequenos em corrente (branch chaining). Use quando o usuário pedir para abrir/criar/subir o MR, ou quando o BahCode mandar `/mr` (botão MR do conjunto ou aba MR da feature), com instruções extras nos argumentos (ex: "Abra em draft", override do pré-voo).
argument-hint: "[instruções]"
---

# Abrir o MR

O BahCode manda `/mr` a partir da worktree do conjunto. O contexto da feature chega pelo hook da worktree ou pelo prompt do Claude do conjunto: card do Jira, descrição da feature (`<inventário>/<id>.doc/description.md`), sub-task do conjunto, work-item do GitLab e a frente de que esta depende (branch chaining). Os argumentos (`$ARGUMENTS`) trazem instruções extras e mandam mais que os padrões abaixo.

## 1. Conferir o escopo

1. Descobrir a base: a branch alvo da frente, se o contexto citar branch chaining; senão a branch padrão do remoto (`git symbolic-ref refs/remotes/origin/HEAD`).
2. Ler o que vai no MR, **só o que está commitado**: `git fetch origin`, `git log --oneline origin/<base>..HEAD` e `git diff origin/<base>...HEAD --stat`. O não commitado da worktree (arquivos alterados, novos ou apagados no `git status`) não vai para o MR: não ler, não validar, não commitar e não bloquear por causa dele; deixar como está.
3. Comparar os commits com a feature (descrição, card, work-item e o que os argumentos citam). Se algum commit trouxer alteração que não faz parte dela (arquivo de outra demanda, debug, config local, `.env`, lixo de build), **não abrir o MR**: listar o que destoa, com arquivo e motivo, e parar. Na dúvida, perguntar.

## 2. Dividir em MRs pequenos (corrente)

Mais MRs pequenos são preferíveis a poucos grandes, mas só quando o MR é grande o bastante para a divisão ajudar a revisão. **Se a mudança toca poucos arquivos (até uns 5 arquivos, ou uns 200 linhas de diff), abrir um MR só, mesmo que os commits formem partes separáveis**: não forçar a corrente, que nesse tamanho só gera MRs vazios de contexto, mais pipelines e mais merges em ordem. O código, os testes dele e a doc da mesma mudança vão sempre juntos. Nesse caso, ignorar o pedido de dividir dos argumentos (e não rodar os `extra-mr`/`mr-base` do BahCode), e dizer na resposta que ficou um MR só pelo tamanho.

Acima desse tamanho, ver se os commits formam mais de uma parte que se sustenta sozinha (ex: refactor preparatório, migração ou contrato, a regra de negócio, a doc de outra frente). Se formarem, **dividir sem perguntar**, em branch chaining, um MR atrás do outro na ordem da dependência:

- A divisão segue a ordem dos commits: cada corte é um commit da branch. MR 1 = `origin/<base>..<corte 1>`, alvo a base; MR 2 = `<corte 1>..<corte 2>`, alvo a branch do MR 1; e assim por diante. A branch atual (que tem todos os commits) fica com o **último** MR da corrente (alvo a branch do penúltimo).
- **Ordem crescente sempre (ver *Ordem da corrente* abaixo):** parte 1 = MR com o menor número = task 1; parte N = MR com o maior número = task N.
- Criar as branches das partes anteriores nos cortes sem reescrever commits: `git branch <tipo>/<key>-<n>-<parte> <sha do corte>` e `git push -u origin <branch>` (dar push também na branch atual).
- Se os commits misturam assuntos de um jeito que só daria para separar reescrevendo-os, não reescrever: separar só o que já está separado por commits (ou seguir com um MR só).
- Cada MR leva o título com a key e a parte (ex: `PRD-123 (1/3) migração da tabela`), e na descrição a seção **Dependência** cita o MR anterior e o próximo da corrente.
- Abrir na ordem, do primeiro ao último (o alvo de cada um precisa existir no remoto), todos com as mesmas flags (`--draft` etc.).
- Não dividir quando a mudança é pequena (acima), quando a branch já tem MR aberto (só atualizar, como no passo 4) ou quando os argumentos pedirem um MR só.
- **No BahCode**, cada MR da corrente é uma **task** do sub-terminal (sub-task + MR + branch, no mesmo workspace e na mesma worktree: cada task tem a sua branch, que o card mostra com o botão de copiar). A task 1 é a da branch que está **em uso na worktree** (o BahCode lê o HEAD dela), então, depois de abrir todos os MRs:
  - `git switch <branch do MR 1>` na worktree (sem nada pendente no `git status`; se houver, avisar e não trocar): assim a task 1 fica com o MR 1. Para continuar uma parte depois, trocar para a branch dela.
  - `'<binário>' extra-mr <feature> <sub-terminal> <link do MR n> --base <link do MR n-1> --subtask <KEY> --branch <branch do MR n>`: uma vez para cada MR do 2º ao último, na ordem, inclusive o da branch que tinha todos os commits. O `<sub-terminal>` vem pronto no pedido: o ID do BahCode (`s…`) ou uma pasta, que o BahCode resolve pelo `HERDR_WORKSPACE_ID` de quem roda; as tasks são do sub-terminal, não da pasta. Omitir o `--subtask` quando não houver uma sub-task só daquela parte (a sub-task da task 1 não se repete).
  - **Não** rodar o `mr-base`: a task 1 (MR 1) sai da base da feature. Se o pedido do BahCode mandar deixar a branch da worktree como o último MR e rodar o `mr-base`, seguir esta ordem mesmo assim (a regra do usuário vale sobre o texto do pedido) e dizer na resposta.
  - Ex. com 3 MRs (!10, !11, !12): `git switch <branch do !10>`, `extra-mr … !11 --base !10 --branch …`, `extra-mr … !12 --base !11 --branch <branch atual>`. Fica task 1 = !10, task 2 = !11, task 3 = !12.

### Ordem da corrente

Task, parte, número do MR e ordem de merge andam juntos e em ordem crescente: task 1 = parte 1/N = o menor número de MR = o primeiro a mergear; task 2 = parte 2/N = o próximo número; e assim por diante. Para isso:

- Abrir os MRs um de cada vez, do primeiro ao último, sem nada entre eles (o GitLab numera na ordem de criação).
- Nunca deixar a task 1 com o último MR (ex. errado: task 2 = !298, task 3 = !299, task 4 = !300, task 1 = !301). Se acontecer, corrigir: `git switch` da worktree para a branch do MR 1, `python3 -I ~/dotfiles/docs/ai/skills/ide-bahcode/scripts/bahcode.py task-rm <feature> <id>` das tasks a mais, `… bahcode.py task <feature> <ws> --mr <link> --base <anterior> --branch <branch>` do 2º ao último, e tirar o need `base` da task 1 (`needs[<ws>]`) no inventário `~/.local/share/bahcode/features/<id>.json`.
- A resposta lista os MRs nessa ordem, com a task de cada um.

## 3. Branch e commits

- Se estiver na branch padrão ou em HEAD solto, criar a branch: `feat/<key do card>` (ou `fix/…`, conforme a natureza), ou `<tipo>/<breve-descricao>` sem card.
- Não commitar nada: o MR leva só os commits que já existem na branch. Se não houver nenhum commit à frente da base, não abrir o MR e avisar.
- `git push -u origin <branch>`.

## 4. Criar o MR

Na corrente (passo 2), repetir para cada MR. Se a branch já tem MR aberto (`glab mr list --source-branch <branch>`), não criar outro: atualizar a descrição se preciso e devolver o link.

Senão, `glab mr create` com:

- `--draft` quando os argumentos pedirem draft;
- `--target-branch <base>` (a da frente, no branch chaining);
- `--title`: `<KEY> <descrição curta>` com card, ou a descrição curta da mudança;
- `--reviewer rafael.maestro1,henrique.aurelio,luiz.nascimento8`: as pessoas que o usuário segue no GitLab (lista fixa, ver *Revisores* abaixo), em todo MR criado, draft ou não, e em cada MR da corrente;
- `--remove-source-branch`, `--yes` e `--description` em Markdown, em português, seguindo o template do repo se houver (`.gitlab/merge_request_templates/`), senão:
  - **Contexto**: o objetivo, a partir da descrição da feature e do card (link `https://contabilizeicontabilidade.atlassian.net/browse/<KEY>`);
  - **O que mudou**: os pontos principais do diff;
  - **Como testar**;
  - **Dependência**: a frente/MR de que este depende, no branch chaining;
  - `Closes <link do work-item>`, quando o conjunto resolve um;
  - o override do pré-voo, quando os argumentos pedirem para registrá-lo.

## 5. Depois de abrir

- Mover no Jira (`transitionJiraIssue` pelo MCP do Atlassian) a sub-task do conjunto (a da task 1) e a de Desenvolvimento `[repo]` para *Pull Request*, só pelos status do fluxo (ignorar outros, como *Code Review*). Na corrente do BahCode, cada task a mais com `--subtask` tem a sua sub-task movida pelo próprio BahCode quando o MR dela abre (e concluída no merge); não mover a sub-task de uma task pelo MR de outra.
- **Atrelar todo MR a uma task do BahCode**, sem perguntar, sempre que a sessão estiver num sub-terminal do BahCode (o contexto da feature chega pelo hook ou pelo pedido): conferir com `python3 -I ~/dotfiles/docs/ai/skills/ide-bahcode/scripts/bahcode.py show <feature>` se o MR já aparece numa task do sub-terminal (o da worktree conta como task 1). Se não aparecer, inclusive em MR avulso aberto depois (correção, achado de teste, outra branch), criar a task: `… bahcode.py task <feature> <ws> --mr <link> --branch <branch> [--subtask <KEY>] [--base <MR anterior>]`. Vale também quando o MR é aberto fora desta skill (`glab mr create` direto).
- Responder com o link de cada MR na ordem da corrente (task 1 = MR 1 = menor número), a task e a branch alvo de cada um e o que foi movido no Jira.

## Revisores

Todo MR que esta skill cria leva como revisores as pessoas que o usuário segue no GitLab. A lista fica fixa aqui, para não ler o `users/:id/following` a cada MR:

| Username | Nome |
| --- | --- |
| `rafael.maestro1` | Rafael Maestro dos Santos |
| `henrique.aurelio` | Henrique Aurelio |
| `luiz.nascimento8` | Luiz Henrique |

- Vale só na criação: num MR que já existe (passo 4), não mexer nos revisores, que podem ter sido trocados à mão.
- Se o `glab mr create` recusar um username (a pessoa saiu ou não tem acesso ao projeto), criar o MR sem ele e avisar na resposta.
- Atualizada em 2026-12-07. Para atualizar (quando o usuário passar a seguir ou deixar de seguir alguém): `glab api "users/27870772/following?per_page=100"` (27870772 é o id do usuário no GitLab) e trocar a tabela e o `--reviewer` do passo 4.

## Push com o glab fora de `/usr/bin`

Se o push (ou fetch) falhar com `/usr/bin/glab auth git-credential get: 1: /usr/bin/glab: not found` e `fatal: could not read Username for 'https://gitlab.com'`, o `~/.gitconfig` aponta o credential helper do GitLab para um caminho velho do glab (hoje ele fica em `~/.local/bin/glab`). Não parar nem pedir ajuda: refazer o comando trocando o helper só nele, pelo glab do `PATH`:

```sh
git -c credential.https://gitlab.com.helper= -c "credential.https://gitlab.com.helper=!$(command -v glab) auth git-credential" push <os mesmos argumentos>
```

O `helper=` vazio zera a lista do `~/.gitconfig` e o segundo `-c` põe o caminho certo. Não alterar o `~/.gitconfig` por conta própria; no fim, avisar o usuário de que a correção definitiva é `git config --global --replace-all credential.https://gitlab.com.helper '!glab auth git-credential' '/usr/bin/glab'`.
