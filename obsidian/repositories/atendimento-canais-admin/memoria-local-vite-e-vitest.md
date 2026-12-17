---
name: memoria-local-vite-e-vitest
description: "Por que o atendimento-canais-admin chega a 8-10 GB de RAM local: vitest com vmMemoryLimit por worker em 20 núcleos e vite dev duplicados por pkill que não casa"
metadata:
  type: reference
tags:
  - atendimento-canais-admin
  - memoria
  - vite
  - vitest
---

# Memória local: vite dev e vitest

Investigado em 2026-12-17, quando o modal Memória do BahCode mostrou um `node` de 8,6 GB no sub-terminal da PRD-183208 e vários `vite dev` no da PRD-183207.

## vitest com vmThreads (o processo de 8-10 GB)

- A PRD-183208 roda os testes em `vmThreads` com `vmMemoryLimit: "512MB"`. O limite é **por worker** e os workers são threads do mesmo processo `node`: sem `--maxWorkers`, o vitest usa quase todos os núcleos (a máquina tem 20), então um `npx vitest run` local pode chegar a ~19 × 512 MB ≈ 9,7 GB num único processo.
- Localmente, rodar com `--maxWorkers=4` (ou `taskset`) segura a RAM; no CI os núcleos são poucos e o problema não aparece.

## vite dev duplicado (Vite 8 + TanStack Start)

- O processo aparece como `node …/vite/bin/vite.js dev --port 3730`, então `pkill -f "vite dev --port 3730"` **não casa** (no comando está `vite.js dev`). O servidor antigo fica vivo, o novo não acha a porta livre e o vite pula sozinho para 3731, 3732… (sem `--strictPort`), e o curl segue batendo no antigo, com a config velha.
- Para derrubar: `fuser -k 3730/tcp` (pela porta) ou `pkill -f "vite.js dev --port 3730"`; para subir, `--strictPort`, para falhar em vez de pular de porta.
- Um vite sozinho fica em ~1,1-1,4 GB depois de servir as páginas (medido com curl, HMR em `__root.tsx` e Chromium navegando 8 rodadas por 7 rotas: estável). O de uso longo chegou a 2-3 GB, com ~0,9 GB de heap JS e o resto nativo (rolldown/oxc/tailwind).

## O que ficou de prevenção (2026-12-17)

- Regra para os agentes em `~/dotfiles/.config/AI_COMMON_INSTRUCTIONS.md`, seção "Servidores locais e testes pesados (RAM)": reaproveitar o dev server da porta, derrubar com `fuser -k`, `--strictPort`, derrubar no fim e vitest local com `--maxWorkers=4`.
- No BahCode (commit `7ead080`), o modal Memória lista abaixo de cada sub-terminal os dev servers repetidos (mesma pasta e ferramenta, fica o mais antigo), com o Encerrar.
