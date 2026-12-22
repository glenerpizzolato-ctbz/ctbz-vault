---
name: ajuste-csat-x-guias
description: "Artefato com a sugestão de ajuste só na Ultimate para CSAT x guias: dois nós no topo do Outbound Especiais em que o botão clicado (lastVisitorMessage) decide o ativo; endpoint, variáveis, números de 30 dias, casos de teste e publicação"
metadata:
  type: reference
tags:
  - artefatos
  - csat
  - agrupamento-guias
  - ultimate
link: https://claude.ai/artifact/2zBsuqoNeWi1MaSAaqUKvv
arquivo: arquivos/ajuste-csat-x-guias.html
slug_artefato: 10153cba-5442-43ea-9849-0141b3049757
criado_em: 2026-12-22
atualizado_em: 2026-12-22
retrato: "versão 1797946048-deb5 · fluxos de prd lidos no dashboard em 22/12/2026 · atendimento-zendesk 32cd7654d · BigQuery 22/11 a 22/12/2026"
---

# Ajuste CSAT x guias (só Ultimate)

Link: https://claude.ai/artifact/2zBsuqoNeWi1MaSAaqUKvv · cópia: [arquivos/ajuste-csat-x-guias.html](arquivos/ajuste-csat-x-guias.html)

Substitui a recomendação de [[prioridade-entre-ativos]]: o Glener decidiu em 22/12/2026 não alterar o envio e resolver na Ultimate.

## Conclusão

- **Etapa 1 (recomendada)**: antes de `ativosEspeciaisCountCsat`, `lastVisitorMessage` em `Sim, quero receber` / `Não, obrigado` e `ativosEspeciaisCountJump >= 1` → Pointer do Jump. Detalhes do fluxo em [[csat-x-ativo-de-guia]].
- **Etapa 2 (opcional)**: no ramo do CSAT, texto que não é botão de CSAT vai para o Jump se ele for o ativo mais recente.
- Guia sempre na frente não serve: 434 CSATs foram respondidos com guia mais antiga ainda aberta, contra 405 com guia mais nova.

## Quando atualizar

Ao decidir a Etapa 2, publicar a nova versão do Outbound Especiais ou mudar os botões dos templates.
