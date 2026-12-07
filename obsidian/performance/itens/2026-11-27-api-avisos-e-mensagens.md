---
name: 2026-11-27-api-avisos-e-mensagens
description: "API do Cadastro de Avisos e Mensagens no atendimento-zendesk: motor de regras, cadastro com histórico, consulta por ticket em tempo real e alcance, em 7 MRs encadeados"
metadata:
  type: project
tags:
  - performance
titulo: "API do Cadastro de Avisos e Mensagens (motor de regras, consulta por ticket e alcance)"
data: 2026-11-27
periodo: 2026QD3
categorias: [entrega, ia]
impacto: alto
fontes: ["[[PRD-179459]]", "[[plano-api-avisos]]", "[[fontes-dados-cliente]]"]
---

# API do Cadastro de Avisos e Mensagens

## Contexto

O épico PRD-164638 substitui os avisos da Bidu e do Painel do Assessor por um app Zendesk em que a operação cadastra recados para o cliente ou para o atendente, com regras de destinatário (OU de regras, E de critérios, "é"/"não é") avaliadas na hora do atendimento. O card PRD-179459 é a API no `atendimento-zendesk`.

## O que fiz

- Plano técnico em artefato (persistência das regras em JSONB, motor único, rotas, fontes de cada critério), com o mapeamento de onde vem cada dado do cliente e as alternativas ao BigQuery D-1 (crm-web em tempo real lendo o Datastore).
- Implementação com IA (Claude Code) em 7 MRs encadeados (!265, !260 a !264, !266): tabelas com histórico e concorrência otimista, motor de regras com 15 critérios, consulta por ticket (crm-web, plataforma, Zendesk, tags de processo), cadastro com papel conferido no servidor, lista com filtros, alcance e planilha.
- Achei a base do alcance pronta no painel-assessor (`cliente_resumo` + `dim_cnae_cliente`, todos os ativos), o que dispensou um manifest novo no painel-sync.
- Identifiquei que a fonte da certificadora devolve "SOLUTI" quando não há certificado e isolei o critério numa sub-task bloqueada (PRD-179805), sem travar o resto.

## Resultado

- 7 MRs em draft, 227 testes no módulo com 100% de cobertura, app subindo no e2e.
- Pendências claras: fonte da certificadora, status "Migrada", comportamento com cliente em ativação.
- 02/12/2026: a pendência da certificadora foi resolvida ao achar a fonte real (certificado digital no cadastro da plataforma, já usada pelo canais-certificado-digital) e validar no BigQuery que o critério ignorava ~59 mil clientes ativos de outras certificadoras (Safeweb 53.817, Soluti 5.240, Valid e outras) e marcava "sem certificado" como Soluti. Corrigido na consulta por ticket e no alcance (atendimento-zendesk !285/!286, zendeskapp-warnings-and-messages !28).
- 07/12/2026: o erro na primeira entrada dos seletores de Grupo de atendimento e Guardião (48 a 60s por pod frio contra o limite de ~30s do proxy do ZAF, em 8 pods de prd) foi diagnosticado pelos logs do Kong e corrigido lendo as tabelas sincronizadas do Zendesk (consulta de ~4 ms em prd, sem chamar a API) (atendimento-zendesk !297).

## Evidências

- [[PRD-179459]], [[plano-api-avisos]] (https://claude.ai/artifact/7mfamWLKVGnosybWnbo3Pe)
- MRs: https://gitlab.com/ctbz/atendimento/geral/atendimento-zendesk/-/merge_requests/265 (1/7) a /266 (7/7)
- Cache frio de grupos e guardiões: [[avisos-mensagens-cache-frio-grupos-guardioes]], https://gitlab.com/ctbz/atendimento/geral/atendimento-zendesk/-/merge_requests/297
