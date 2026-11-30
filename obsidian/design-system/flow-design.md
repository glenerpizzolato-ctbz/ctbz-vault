---
name: flow-design
description: "MCP Flow Design: o caminho oficial para o Claude montar telas com os componentes do Design System CTBZ e entregar como MR; como conectar no Claude Code, conferir, usar e o limite (não atende React para navegador)"
metadata:
  type: reference
tags:
  - design-system
  - flow-design
  - mcp
---

# Flow Design (MCP do Design System)

O caminho oficial para o Claude usar o design system é o MCP **Flow Design** (`https://flow-design-549865414793.us-central1.run.app/mcp`), documentado no Outline em "Flow Design — comece aqui" (https://outline.ctbz.com.br/doc/flow-design-h721xQwmsg). A coleção "Design System CTBZ" (https://outline.ctbz.com.br/doc/design-system-ctbz-Y1kfx21NKc) tem a doc de cada componente Vue (Button, Select, TextInput, Tabs, Badge, Tag, Timeline, CSAT, EmptyState etc., com props) e "componentes do Design System" é um levantamento de telas do APP contra o DS.

- **Conectar:** já vem como conector da organização no claude.ai ("FLOW DESIGN"). No Claude Code, rodar `/mcp`, escolher `claude.ai FLOW DESIGN` e autenticar com a conta Google da empresa. Alternativa por comando: `claude mcp add --transport http --scope user flow-design https://flow-design-549865414793.us-central1.run.app/mcp` e depois `/mcp` → Authenticate.
- **Conferir:** com o repositório aberto, perguntar "O Flow Design está funcionando?". Se disser que falta acesso ao projeto, quem libera é o DevOps (o acesso é da conta de sistema).
- **Trilha web (Plataforma):** Node 22, `gcloud` logado com o e-mail da empresa (os componentes vêm de um registro interno de pacotes), "permission denied" no install = pedir acesso ao DevOps, "acesso expirado" = renovar o login.
- **Trilha APP:** o app e o repositório do design system na máquina; a tela nasce no DS e aparece no app (emulador).
- **Uso:** sempre começar o pedido com "Use o Flow Design para…", senão o Claude programa a tela por fora do fluxo. Ele reaproveita tela pronta ou traduz o desenho para componentes do DS (nada inventado: o que não existe vira "não coube" com alternativa), combina de onde vem cada dado e os estados carregando/erro/vazio e entrega como MR em cada repositório tocado (no APP, o MR do DS entra primeiro).
- **Limite (testado em 2026-11-30, Flow Design v0.1.42):** a conexão e o GitLab (leitura e escrita) funcionam, mas o `design_diagnostics` recusa projeto **React para navegador** (`PRECONDITION_FAILED`, ex: `zendeskapp-warnings-and-messages`). A trilha web atende projetos Vue/Nuxt (os componentes do Outline são Vue). Para incluir um projeto React, é preciso pedir suporte ao time que mantém o Flow Design.

## Ferramentas do MCP

`design_diagnostics` (confere conexão, GitLab e projeto; não altera nada), `design_start` (reaproveitar tela pronta), `design_from_sketch` (desenho do Claude Design `.dc.html` ou imagem), `design_screen_create` (tela nova, gravada no repositório do DS), `design_conventions_confirm`, `design_integration_map` (de onde vem cada dado e estados), `design_scaffold` (gera os arquivos), `design_publish` (abre o MR), `design_status` (acompanha a revisão). O servidor não lê disco: devolve `fileWrites` para gravar e `nextStep`, e toda chamada leva `repoContext` com `root` e `projectPath` (do `git remote get-url origin`).

## Diagnóstico de 2026-11-30

No `zendeskapp-warnings-and-messages` (`ctbz/atendimento/geral/zendeskapp-warnings-and-messages`): serviço na v0.1.42, trilha web ligada, GitLab conectado com leitura e escrita, mas `tudoCerto: false` com `PRECONDITION_FAILED` ("este projeto usa React para navegador"). Para incluir o projeto, pedir suporte ao time que mantém o Flow Design.

Docs no Outline: [[outline-design-system-ctbz]].

Outros MCPs internos: [[_mcps-indice|MCPs]].
