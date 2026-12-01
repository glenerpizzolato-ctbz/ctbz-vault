---
name: bahcode-db-query-pii
description: "Trava de PII do `bahcode db-query` (consulta de prod só leitura do painel de PRCs): colunas pessoais bloqueadas até no WHERE, LIMIT obrigatório e como contornar"
metadata:
  type: reference
tags:
  - db
  - bahcode
  - prc
---

# Trava de PII do `bahcode db-query`

O comando de consulta de prod do painel de PRCs (`~/repositories/ide-bahcode/target/release/bahcode db-query <serviço> "<SELECT>"`) recusa a consulta antes de rodar:

- **Coluna pessoal fora de `count(...)`**: `dado pessoal (<coluna>) fora de um count(...)`. Vale em qualquer lugar da consulta, **inclusive no `WHERE` e dentro de `count(*) FILTER (WHERE …)`**. Bloqueadas vistas: `name` (até `email_templates.name`), `address` (contato-service), `requester_email` só passa dentro de `count(*) FILTER (...)`.
- **Sem agregação, precisa de `LIMIT` ≤ 50**: `sem agregação, a consulta precisa de LIMIT de até 50` (inclusive no `information_schema`).
- Passam: `email_replications."to"` (email-service) no `WHERE`, `comments`/`comments_formatted` do atendimento-zendesk.

## Como contornar

- Filtrar por chave não pessoal: CNPJ (`organization_cnpj`, `company_identifier.code`), `requester_id`, `template_id` (e buscar o nome do template à parte).
- Comparar o e-mail sem exibi-lo: `count(*) FILTER (WHERE lower(requester_email) = '…')` agrupado por `id` (funcionou no atendimento-zendesk; no contato-service o `address` é bloqueado até assim).
- Caso real: [[PRCs/_prcs-indice|PRC-155922]] (01/12/2026), cliente sem receber e-mail do atendimento.
