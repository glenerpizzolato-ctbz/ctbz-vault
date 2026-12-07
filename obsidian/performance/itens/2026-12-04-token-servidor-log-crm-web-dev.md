---
name: 2026-12-04-token-servidor-log-crm-web-dev
description: "Durante o E2E do status de migração (Avisos e Mensagens), achado que o crm-web de dev loga em texto puro o token server-to-server em toda chamada; prd não registra a linha"
metadata:
  type: project
tags:
  - performance
titulo: "Token server-to-server do crm-web em texto puro no log de dev"
data: 2026-12-04
periodo: 2026QD3
categorias: [seguranca]
impacto: medio
fontes: ["[[testar-dados-cliente-dev]]", "[[testes-e2e-avisos-mensagens]]"]
---

# Token server-to-server do crm-web em texto puro no log de dev

## Contexto

Investigando por que a consulta por ticket do Avisos e Mensagens dava 502 em dev (E2E dos status Em migração/Migrada), segui as chamadas no Cloud Logging do `contabilizeiapp-dev-03`.

## O que fiz

Identifiquei que o filtro server-to-server do crm-web (back-core) grava em INFO `Server to server AUTH_TOKEN = <token>` em toda requisição autenticada por servidor. Conferi que em prd (`contabilizeiapp`) a linha não aparece no dia, e registrei a armadilha no vault sem copiar o valor.

## Resultado

Risco documentado: qualquer pessoa com leitura de logs do projeto de dev consegue o token de servidor usado pelo atendimento-zendesk para chamar o crm-web de dev. Correção sugerida: tirar o token do log no back-core (ou mascarar) e trocar o token de dev.

## Evidências

- [[testar-dados-cliente-dev]] (seção "Armadilha de segurança")
