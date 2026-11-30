---
name: flow-sdd
description: "Flow (flow-cli): ferramenta de desenvolvimento orientado a especificação (SDD) do time Plataforma IA - refine → plan → build com agentes, specs em flow-specs/, comandos /flow.* no Claude/Copilot, instalação pelo PyPI do GitLab e telemetria; usado pelo time até ~ago/2026 e abandonado"
metadata:
  type: reference
tags:
  - mcps
  - flow
  - sdd
  - ia
---

# Flow (SDD)

Ferramenta de **spec-driven development** do time Plataforma IA (`ctbz/inteligencia-artificial-processos/sdlc/flow`, com o servidor `sdlc/flow-mcp` ao lado). É um CLI (`flow-cli`, comando `flow`) que instala no repositório os comandos `/flow.*` para o agente (Claude Code ou GitHub Copilot) e conduz a feature em fases, com uma pasta de spec por feature. Docs: "Flow - Quick Start" (https://outline.ctbz.com.br/doc/flow-quick-start-V3YSoGzzl1) e "Flow - Documentação Completa" (https://outline.ctbz.com.br/doc/flow-documentacao-completa-KyEDumbLdL), coleção "Desenvolvimento Orientado a IA".

**Situação no time:** usamos algumas vezes e paramos. Instalado aqui na v1.0.18 (via `uv tool`); há `flow-specs/` em 18 repositórios de `~/repositories` (ex: `atendimento-zendesk` com as specs `001`…`012` de WhatsApp ativo e flows, `emissor-whatsapp`, `atendimento-canais-admin`, `plataforma-crm-web`), a última de 31/08/2026. O repositório `~/repositories/flow` é só um sandbox de telemetria ([[_flow-indice|flow]]).

## Fluxo

1. `flow init .` no terminal (gera `.flowflow/` e os comandos em `.claude/commands/flow.*.md`; `--ai claude,copilot` para escolher o agente). Depois de `pipx upgrade flow-cli`, rodar `flow upgrade` no projeto (migrations).
2. `/flow.refine` — conversa para levantar objetivo, escopo e critérios de aceite (a 1ª pergunta é sempre o PRD/ticket; com o MCP da Atlassian, basta passar a key). Gera `flow-specs/<NNN-feature>/spec.md`. Modo planejamento: não escreve código.
3. `/flow.plan @flow-specs/<feature>` — plano técnico e quebra em work packages (`tasks/WP01-….md`, com lanes planned → doing → for_review → done).
4. `/flow.build @flow-specs/<feature>` — agentes implementam os WPs em sequência numa branch dedicada (desde a v1.0 sem worktrees). O build exige o Copilot CLI autenticado (`copilot login`); trocar agente com `flow build --resume --impl-agent opencode`.
5. `/flow.quick` para tarefa pequena num passo só, `/flow.dashboard` para acompanhar, `flow merge` para fechar.

No chat do VS Code a pasta é passada com `#`, no terminal com `@`. `meta.json` da feature guarda `mission` (`software-dev`, `research`, `documentation`), `prd_id`, `target_branch` e `implementation_path` (`direct` ou `full`).

## Instalação

Python ≥ 3.11, pipx e um PAT do GitLab (`read_api`) no `PIP_EXTRA_INDEX_URL` apontando para o PyPI do projeto GitLab `66189044` (nunca commitar o token). `pipx install flow-cli`; se der "No matching distribution", o `PIP_EXTRA_INDEX_URL` está errado.

## Telemetria

`.flowflow/config.yaml` manda métricas (tempo e loops por WP) para `https://ctbz-observability-ai-…run.app/flow/metrics` (`sdlc/ctbz-observability-ai`); `flow telemetry emit --feature <slug>` emite manualmente.
