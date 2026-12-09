---
name: atendimento-off-indice
description: "Índice do Atendimento OFF (IA atendimento por e-mail/formulário/API no Zendesk): ecossistema contador-inteligente-off + inbound-outbound-ai + aida-back, filtros, espera, pública x privada, flags, tags, links e acessos"
metadata:
  type: reference
tags:
  - atendimento-off-indice
---

# Atendimento OFF (IA por e-mail)

Projeto do time novo (a partir de 12/2026): a IA (Contador Inteligente / Jarvis) responde no Zendesk os tickets assíncronos (e-mail, formulário, API). O resumo visual é o artefato [[atendimento-off-contabilizei|Atendimento OFF Contabilizei]]; a referência viva, com arquivo e linha, é o `docs/mapa-ecossistema.md` do repositório `contador-inteligente-off`.

- [[ecossistema-atendimento-off|Ecossistema do Atendimento OFF]] — caminho da mensagem (Zendesk → IO → OFF → aida-back → IO → atendimento-zendesk), espera de 15–30 min, os 17 filtros em ordem, decisão pública x privada, flags do ConfigCat e tags do Zendesk
- [[links-e-acessos-atendimento-off|Links e acessos]] — repositórios, docs, planilhas, canal de alertas, painéis, Cloud Run, tópicos Pub/Sub, filas Cloud Tasks, Firestore, bucket, BigQuery e acessos necessários
