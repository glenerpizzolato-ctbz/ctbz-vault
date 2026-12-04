---
name: diagramas-archify-html-share
description: "Padrão proposto pelo Rafael Maestro (meta-webhooks !8, ADR-005, 26/11/2026) para documentação de repositório para humanos: diagramas Archify em docs/diagrams/*.json versionados no repo, com citações de arquivo:linhas conferidas pelo finalize, HTML gerado fora do git e publicado no HTML Share sempre no mesmo slug com --update depois do merge; regra no AGENTS.md para manter atualizado"
metadata:
  type: reference
tags:
  - artefatos
  - html-share
  - documentacao
fonte: https://gitlab.com/ctbz/experts/atendimento-canais/meta-webhooks/-/merge_requests/8
criado_em: 2026-12-04
---

# Diagramas Archify versionados e publicados no HTML Share

Ideia lançada no chat Engenharia Canais | Devs em 26/11/2026 (Rafael Maestro), com apoio do time (Henrique sugeriu versionar também os MRs para rastrear decisões). Referência: meta-webhooks !8, publicados em https://html-share.ctbz.com.br/h/meta-webhooks-architecture e https://html-share.ctbz.com.br/h/meta-webhooks-sequence-post.

## Como funciona

- **Fonte no repo**: `docs/diagrams/<nome>.json` no formato do [Archify](https://archify.si) (tipos: architecture, sequence, workflow, dataflow, lifecycle), com `meta.locale: pt-BR` e traduções.
- **Citações conferidas**: cada componente tem `sources` (arquivo e linhas). O `finalize` confere as citações no commit de `meta.repository.revision` e reprova se alguma não existir. Por isso: commitar o código antes, depois trocar a `revision` pelo sha e rodar o finalize.
- **HTML fora do git**: gerado em `.archify/` (no `.gitignore`) com `node .claude/skills/archify/bin/archify.mjs finalize <tipo> docs/diagrams/<x>.json .archify/<slug>.html --repo-root . --quality showcase`.
- **Skill não vendorada**: `skills-lock.json` fixa archify e archify-pr; restaurar com `npx skills@latest experimental_install --agent claude-code`. O lockfile sai do Biome (o CLI grava com 2 espaços).
- **Publicação**: depois do merge, na master (com squash o sha da branch some, então trocar a `revision` pelo sha da master e rodar o finalize de novo): `publish_gcs.py <html> --slug <slug> --title "<repo>: <assunto>" --update --note "<mudança> (!<iid>)"`. Slug fixo `<repo>-<assunto>`.
- **Regra para manter atualizado**: ADR no repo com a decisão e as alternativas descartadas (Mermaid, SVG commitado, Confluence, vendorar a skill) e no `AGENTS.md` uma regra dura + seção "Diagramas" com quando atualizar (quais pastas/arquivos mudam o diagrama), como regenerar e a tabela HTML · slug · título.

## Onde está sendo aplicado

- meta-webhooks (origem).
- Demanda "Documentação zendeskapp e atendimento-zendesk" (BahCode `f1796395129831`, 04/12/2026): zendeskapp-warnings-and-messages e o módulo `src/domain/zendeskapps/warnings-and-messages` do atendimento-zendesk.

Relacionado: [[compartilhar-com-o-time]], [[plano-api-avisos]].
