---
name: artefatos-indice
description: "Índice dos artefatos do Claude (páginas publicadas em claude.ai/artifact) que valem a pena guardar: uma nota por artefato com link, assunto, fontes e o HTML versionado em arquivos/"
metadata:
  type: reference
tags:
  - artefatos-indice
---

# Artefatos

Páginas geradas pelo Claude e publicadas como artefato (claude.ai/artifact) que viraram referência. Cada artefato tem uma nota `<slug>.md` (link, o que mostra, retrato de quando, fontes, notas relacionadas) e o HTML-fonte em `arquivos/<slug>.html`, para republicar no mesmo link ou recriar se o link se perder.

Para atualizar: editar `arquivos/<slug>.html` e publicar com a ferramenta Artifact passando o `url` da nota (mantém o link); depois atualizar `atualizado_em` e o resumo da nota.

Para **compartilhar com o time** (HTML Share: como publicar, versões, marcações, assinaturas e permissões), ver [[compartilhar-com-o-time]].

## Documentação de repositório

- [[diagramas-archify-html-share|Diagramas Archify no HTML Share]] — padrão do meta-webhooks !8 (ADR-005): diagramas JSON versionados no repo com citações conferidas, publicados no mesmo slug com --update após o merge

## WhatsApp ativo

- [[mapa-whatsapp-ativo|Mapa do WhatsApp Ativo]] — Projeto do template (squad) x Atendimento do envio (integracao): quais templates aparecem, como cada campo do envio é preenchido, número de saída, resposta e opt-out, com simulador

## Avisos e Mensagens

- [[plano-api-avisos|Plano da API de Avisos e Mensagens]] — Regras de destinatários em OU de E (protótipo), persistência em JSONB, contrato REST, motor único e MRs do PRD-179459

- [[atendimento-zendesk-avisos-architecture|Aplicativo Zendesk - Mensagens e Avisos - Back ADR]] — módulo do atendimento-zendesk: rotas, guard, motor, dados e serviços; fonte em docs/ do repo (!294)
- [[zendeskapp-warnings-and-messages-architecture|Aplicativo Zendesk - Mensagens e Avisos - Front ADR]] — app Zendesk: telas, chamada pelo proxy ZAF, parâmetros e deploy; fonte em docs/ do repo (!31)

## Pendências do cliente

- [[plano-pendencias-cliente|Plano da API de pendências do cliente]] — PRD-180705: fluxograma de onde sai cada uma das 22 pendências (Painel no Postgres x Central de Rotinas), empresas inativas e diferenças do plano em relação ao pedido
- [[plano-front-avisos-pendencias|Plano do front de Avisos e Pendências]] — PRD-180706: tela do protótipo interativa com a origem de cada bloco e fluxograma do dado até a fonte; back em prd, contratos, erros e plano do front

## Holerite / Experts

- [[fluxo-holerite-email|Fluxo do Holerite por E-mail]] — BPMN do envio de hoje (function → html-to-pdf → Mandrill) x proposta (function → html-to-pdf → email-service/HubSpot), com pré-requisitos e riscos
