---
name: nome-whatsapp-agrupamento-experts
description: "Artefato: qualidade do nome do responsável usado no WhatsApp do agrupamento Experts em 12 meses (202512–202611), para o {{nome}} obrigatório do template Utility empacotamento_guias_experts_sn_default_v2"
metadata:
  type: reference
tags:
  - artefatos
  - microsservico-agrupamento-guias
  - whatsapp
  - template
link: https://claude.ai/artifact/WK8DYeBzCei1WiLqujWB4U
arquivo: arquivos/nome-whatsapp-agrupamento-experts.html
slug_artefato: ed60db30-300d-4918-a878-d1a8b1e86a59
criado_em: 2026-12-18
atualizado_em: 2026-12-18
retrato: "banco prd_atendimento_canais_ms_agrupamento_guias (só leitura) em 2026-12-18, competências 202512 a 202611"
---

# Nome no WhatsApp do agrupamento Experts

Link: https://claude.ai/artifact/WK8DYeBzCei1WiLqujWB4U · cópia: [arquivos/nome-whatsapp-agrupamento-experts.html](arquivos/nome-whatsapp-agrupamento-experts.html)

## O que mostra

Quantos envios de WhatsApp do agrupamento Experts teriam o `{{nome}}` correto no template novo (`empacotamento_guias_experts_sn_default_v2`), por tipo de problema e por competência.

## Conclusão

- 275.166 controles de WhatsApp em 12 meses; **274.681 (99,82%) com nome correto**, 485 com problema (~40/mês).
- Barrariam o envio: 34 vazios (já viram `DADOS_INCOMPLETO` hoje) e 31 com mais de 4 espaços seguidos (a Meta rejeita; `trim` resolve).
- Saem estranhos: 310 nomes de empresa, 85 com caracteres estranhos, 25 com e-mail/dígitos.
- Forma: 56% em MAIÚSCULAS; recomendação de primeiro nome em Title Case + fallback neutro.

## Como foi medido

`controle_notificacao` (`WHATSAPP`) ⨝ `grupo_guia`, plano `EXPERT_ESSENCIAL`/`EXPERT_PRO` (plano nulo antes de 202609 = Experts, único com WhatsApp). Nome = `nome_responsavel` ou `contato->>'nome'`. Classificação por regex (empresa: LTDA, EIRELI, ME, consultoria…; tirar "sa"/"mei"/"cia", que são sobrenomes). O `prd_*` é read-only: usar CTE, não `create temp view`.

## Desdobramento

Por causa desses problemas (e do telefone notificado não ser do responsável em ~10,6% dos envios), foi criado o template `empacotamento_guias_experts_sn_default_v3`, com `{{periodo}}` (`MM/AAAA`) no lugar do nome. Ver [[notificacao-agrupamento-experts-bp-lp]].

## Quando atualizar

Se a regra de saneamento do nome mudar ou para medir de novo depois da troca do template.

## Relacionadas

- [[notificacao-agrupamento-experts-bp-lp]]
- [[relatorio-notificacoes-dia-15]]
