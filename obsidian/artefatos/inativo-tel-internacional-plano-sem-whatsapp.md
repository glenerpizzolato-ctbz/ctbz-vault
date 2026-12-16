---
name: inativo-tel-internacional-plano-sem-whatsapp
description: "Mapa do bot main da Ultimate: por que empresa inativa com telefone internacional cai em 'plano sem WhatsApp' (o ramo tel-internacional/find pula a autenticação basico-padrao) e como deveria ir ao menu de inativos, com opções de correção e cenários de teste"
metadata:
  type: reference
tags:
  - artefatos
  - ultimate
  - whatsapp
  - clientes-inativos
link: https://claude.ai/artifact/EkaTQHf4WTRy9xwyd9PsyD
url: https://claude.ai/artifact/EkaTQHf4WTRy9xwyd9PsyD
arquivo: arquivos/inativo-tel-internacional-plano-sem-whatsapp.html
criado_em: 2026-12-15
atualizado_em: 2026-12-15
retrato: "relato do Glener sobre a correção no Id Empresa Auth, consulta CNPJ em prd e código do atendimento-zendesk em 2026-12-15"
---

# Inativo com telefone internacional → "plano sem WhatsApp"

Artefato: https://claude.ai/artifact/EkaTQHf4WTRy9xwyd9PsyD (privado; HTML em `arquivos/inativo-tel-internacional-plano-sem-whatsapp.html`).

## O que mostra

- Visão geral: como o telefone BR (Count → Id Ativacao → Cliente Inativo sem `CNPJ`) e o internacional (Count v3 → Auth → Cliente Inativo com `CNPJ` + `empresaInativa`) chegam ao Cliente Inativo.
- Dois fluxogramas da esquerda para a direita, com botão Antes/Depois e as decisões novas em laranja: `Id Empresa Auth` v03 → v04 (`empresaInativa?` depois de Warmup + Flags) e `Cliente Inativo` v05 → v06 (`CNPJ na sessão?` + `empresaInativa?` → atalho para horário e menu por `motivoStatus`).
- O `motivoStatus` na consulta CNPJ, por que a condição ficou no Auth, o alerta dos ponteiros de teste e a tabela de cenários (A, B3, B11, B12, C4–C6).

## Conclusão

A correção do PRD-182915 é só na Ultimate: condição `empresaInativa` no Auth, atalho com `CNPJ` + `empresaInativa` no Cliente Inativo (evita perguntar o CNPJ 2x e mantém o B3 como antes) e `motivoStatus` mapeado na consulta CNPJ.

## Quando atualizar

Quando o caso de borda de 2+ inativas for corrigido e quando a correção entrar em prd.

## Relacionadas

- [[inativos-telefone-internacional]]
- [[PRD-182915]]

- [[alerta-barrado-whatsapp]]
- [[categoria-plano-autenticacao-whatsapp]]
- [[PRD-172999 - Cadastro de telefone internacional]]
- [[clientes-inativos-cnpjs-teste]]
