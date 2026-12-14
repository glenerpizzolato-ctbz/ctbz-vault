---
name: 2026-12-11-remocao-templates-inativos-meta
description: "Remoção na Meta dos templates de WhatsApp inativados, para a WABA não bater o limite de 6.000 templates (estava em ~5.000)"
metadata:
  type: project
tags:
  - performance
titulo: "Templates de WhatsApp inativados passam a ser removidos da Meta (limite de 6.000 da WABA)"
data: 2026-12-11
periodo: 2026QD3
categorias: [entrega, qualidade]
impacto: alto
fontes: ["[[PRD-182439]]", "[[chave-meta-graph-api]]"]
---

# Templates de WhatsApp inativados passam a ser removidos da Meta

- **Período:** 2026QD3 · **Categorias:** entrega, qualidade · **Impacto:** alto

## Contexto

A WABA de prd ("Contabilizei - Zendesk Prod") tem limite de 6.000 templates e já estava em ~5.000, subindo rápido (de 4.200 para 5.000). Inativar um template no atendimento-zendesk só marcava `ativo = false`: o template continuava ocupando o limite, e bater o teto travaria a criação de templates de todas as integrações de WhatsApp ativo.

## O que fiz

- Validei com evidência qual credencial remove template: o token da Graph API de dev não tinha a WABA atribuída; a Sunshine remove, mas tem rate limit apertado e cache na listagem; o token de prd cria e remove (template de teste criado e removido, respostas guardadas).
- Descobri que os templates de dev ficam na mesma WABA de prd e que todas as integrações de prd dividem essa WABA, o que levou a remover sempre por `hsm_id` (nunca por nome) para dev não apagar template de prd.
- Card, sub-tasks e corrente de 3 MRs: campo `is_deleted_in_meta` (!317), evento assíncrono na inativação com `dont_remove_in_meta` + consumer que remove na Meta, tópico/sub/DLQ no padrão de nomes do time, criados à mão com os comandos prontos na sub-task (!318, PRD-182446) e bloqueio da reativação de template removido (!319).

## Resultado

- Cada inativação passa a liberar uma vaga no limite da WABA, sem depender da Sunshine. Base para a rotina que vai remover os ~660 templates já inativos em prd (contagem por integração em 2026-12-11).

**Limpeza do estoque em prd (PRD-182468, 2026-12-11)**: antes, cruzei a lista da Meta com o banco de prd e salvei o backup dos `components` dos 440 inativos que ainda estavam lá (anexado no card). Depois publiquei os eventos de remoção em 11 lotes, verificando cada lote na Meta, no banco e nos logs do worker. Resultado: a WABA caiu de **5.271 para 4.831 templates** (de 88% para 80% do limite de 6.000, com 1.169 vagas livres em vez de 729), em cerca de 20 minutos, com **0 falhas** e sem nenhum template de dev afetado (remoção por `hsm_id`). Também encontrei 949 templates ativos no banco que não existem mais na Meta.

**Templates só de dev (PRD-182498, 2026-12-14):** recontei os 72 templates que só existiam no banco de dev e confirmei que nenhum foi usado em prd (seis tabelas do banco de prd). Fiz o backup e, na primeira tentativa de remoção, descobri que o app da Meta dos tokens de dev e prd tinha sido arquivado (erro `5258004`). Isso já estava quebrando a remoção na Meta ao inativar templates em prd: 5 templates `pos_*` ficaram pendentes no mesmo dia. Cortei o loop de reentrega do consumer de dev e removi os 72 pela Sunshine, com uma trava contra ids e nomes de prd: **73 removidos (72 + 1 língua extra), 0 falhas**, validados com um segundo DELETE (72 × not found). A rotina virou a skill `clean-meta-templates`.

## Evidências

- Jira: [[PRD-182439]] (sub-tasks PRD-182440, PRD-182441, PRD-182443, PRD-182444)
- MRs: atendimento-zendesk !317, !318, !319
- Notas: [[chave-meta-graph-api]], [[PRD-182498]]
- Limpeza: [[PRD-182468]] (backup e comentário no card), artefato [[limpeza-templates-meta]] (https://claude.ai/artifact/S8g7cF3myspU7PYyDad14U)
