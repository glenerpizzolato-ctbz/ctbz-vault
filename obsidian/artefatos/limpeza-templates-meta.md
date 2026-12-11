---
name: limpeza-templates-meta
description: Artefato de uma página sobre a limpeza dos templates inativos da Meta em prd (PRD-182468), com problema, frentes, arquitetura, flag dont_remove_in_meta, regra de ativação e números antes e depois
metadata:
  type: reference
tags: [artefato, mensagem-ativa, whatsapp-ativo, meta, templates, atendimento-zendesk]
link: https://claude.ai/artifact/S8g7cF3myspU7PYyDad14U
arquivo: arquivos/limpeza-templates-meta.html
html_share: https://html-share.ctbz.com.br/h/zendesk-whatsapp-ativo-templates-inativacao
criado_em: 2026-12-11
atualizado_em: 2026-12-11
retrato: "contagem na Graph API e banco de prd em 2026-12-11 por volta das 19:25 UTC; código do atendimento-zendesk em origin/master 8f430f5c9"
---

# Limpeza de templates da Meta

A página mostra:
1. O problema: a WABA estava com 5.271 de 6.000 templates, e inativar não removia na Meta.
2. As frentes da solução: remover ao inativar (PRD-182439), limpar o estoque (PRD-182468) e, como próxima frente, os pouco utilizados.
3. A arquitetura, em diagrama BPMN com raias (origem, API, Pub/Sub, worker, Meta): `/disable` → tópico `atendimento-zendesk.p2p.whatsapp-template-inativado` → sub `atendimento-zendesk.sub.remover-template-meta` → `worker-whatsapp-ativo` → DELETE por `hsm_id`. Inclui a flag `dont_remove_in_meta`, que inativa sem remover na Meta.
4. A regra de ativação: o `/enable` recusa template com `is_deleted_in_meta = true`.
5. O resultado: 5.271 → 4.831, com 440 removidos e nenhuma falha.

**Conclusão**: a limpeza levou a WABA de 88% para 80% do limite (729 → 1.169 vagas).

**Quando atualizar**: ao executar a frente dos pouco utilizados, ou numa nova rodada de limpeza.

Relacionadas: [[PRD-182468]], [[chave-meta-graph-api]], [[_mensagem-ativa-indice]].
