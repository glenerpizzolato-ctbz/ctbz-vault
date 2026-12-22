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

## Atendimento OFF (IA por e-mail)

- [[atendimento-off-contabilizei|Atendimento OFF Contabilizei]] — guia visual narrado (recebido do time novo): caminho da mensagem Zendesk → IO → OFF → aida-back → atendimento-zendesk, filtros, espera, pública x privada, flags, tags, links e acessos

## Concierge e Copilot

- [[mapa-concierge-copilot|Mapa do Concierge e Copilot]] — qual plano é atendido por qual sistema (Concierge Experts no canais-adk x AIDA no aida-back), qual copilot o assessor recebe, repositórios, diagrama de como conversam, telas de gestão e flags

## WhatsApp ativo

- [[mapa-whatsapp-ativo|Mapa do WhatsApp Ativo]] — Projeto do template (squad) x Atendimento do envio (integracao): quais templates aparecem, como cada campo do envio é preenchido, número de saída, resposta e opt-out, com simulador
- [[limpeza-templates-meta]] — limpeza dos templates inativos da Meta em prd (PRD-182468): problema, arquitetura, flag `dont_remove_in_meta`, regra de ativação e resultado 5.271 → 4.831
- [[ajuste-csat-x-guias|Ajuste CSAT x guias]] — sugestão só na Ultimate: o botão clicado decide o ativo (dois nós no Outbound Especiais), com números, casos de teste e publicação
- [[prioridade-entre-ativos|Prioridade entre ativos]] — conflito CSAT x aviso de guias (PRD-183160): validação da ideia e 5 propostas, recomendada a prioridade no backend

## Avisos e Mensagens

- [[plano-api-avisos|Plano da API de Avisos e Mensagens]] — Regras de destinatários em OU de E (protótipo), persistência em JSONB, contrato REST, motor único e MRs do PRD-179459

- [[atendimento-zendesk-avisos-architecture|Aplicativo Zendesk - Mensagens e Avisos - Back ADR]] — módulo do atendimento-zendesk: rotas, guard, motor, dados e serviços; fonte em docs/ do repo (!294)
- [[zendeskapp-warnings-and-messages-architecture|Aplicativo Zendesk - Mensagens e Avisos - Front ADR]] — app Zendesk: telas, chamada pelo proxy ZAF, parâmetros e deploy; fonte em docs/ do repo (!31)

## Pendências do cliente

- [[plano-pendencias-cliente|Plano da API de pendências do cliente]] — PRD-180705: fluxograma de onde sai cada uma das 22 pendências (Painel no Postgres x Central de Rotinas), empresas inativas e diferenças do plano em relação ao pedido
- [[plano-front-avisos-pendencias|Plano do front de Avisos e Pendências]] — PRD-180706: tela do protótipo interativa com a origem de cada bloco e fluxograma do dado até a fonte; back em prd, contratos, erros e plano do front

## PRCs

- [[optout-survey-blocklist-csat|Blocklist do CSAT → opt-out SURVEY]] — antes (blocklist por CNPJ) x depois (opt-out SURVEY por endereço), caso a caso dos 5 CNPJs e o plano de requisições ao contato-service (PRD-168944)
- [[prc-156728-basico-sem-jira-abertura|Básico sem Jira de abertura → número não cadastrado]] — BPMN do bot main: regra de 30/11 no Id Empresa Auth desvia Básico sem Jira de abertura para OTP; antes e depois, evidências por hora e correção proposta (PRC-156728)

## Impostos / agrupamento de guias

- [[fluxo-microsservico-agrupamento-guias|Fluxo do agrupamento de guias]] — fluxo completo do microsservico-agrupamento-guias: gatilho do dia 15 (3 lotes do faturamento-worker), seleção de guias e parcelas, PDF, alterações, status com números de prod, diagnóstico, crons e roteamento da notificação, callbacks, retry, rotas e armadilhas
- [[permissoes-consumer-agrupamento-guias|Permissões por consumer no agrupamento]] — onde limitar quais consumers do Kong chamam cada rota: hoje (Kong por serviço, antes do MR !107), Kong por rota ou Kong + serviço; diagramas, critérios e a brecha do cluster que nenhum fecha
- [[nome-whatsapp-agrupamento-experts|Nome no WhatsApp do agrupamento Experts]] — 99,8% dos 275 mil envios de 12 meses teriam o `{{nome}}` correto no template Utility; 485 com problema (vazio, espaços, empresa, e-mail) e recomendação de saneamento

## Holerite / Experts

- [[fluxo-holerite-email|Fluxo do Holerite por E-mail]] — BPMN do envio de hoje (function → html-to-pdf → Mandrill) x proposta (function → html-to-pdf → email-service/HubSpot), com pré-requisitos e riscos

## Infra e monitoramento

- [[uptime-kuma-canais-admin|Uptime Kuma no canais-admin]] — Kuma → Kong (consumer key-auth no header) → Cloud Run; como funciona o consumer, o exemplo do CRM (health do próprio Kong) e as opções A-D (PRD-181635)

## Segurança

- [[ingress-experts-functions|Ingress das experts-functions]] — PRD-183049: hoje x proposta (ingress internal), quem chama cada function e o egress ALL_TRAFFIC do email-holerites para chegar no html-to-pdf
- [[bots-api-kong-permissoes|Kong do bots-api: permissões por consumidor]] — matriz dos 10 consumers × grupos de rotas com uso real (log do Kong de prd) e decK proposto com uma rota/grupo ACL por permissão

## Bot de WhatsApp (Ultimate)

- [[avisos-antes-do-router|Avisos antes do router]] — mensagens de aviso do bot: hoje só no Menu Inic Experts; plano para movê-las antes do Journey router com público TODOS/BP/EXPERTS (bots-api, experts-admin, Ultimate)
- [[inativo-tel-internacional-plano-sem-whatsapp|Inativo com telefone internacional]] — por que empresa inativa com telefone internacional cai em "plano sem WhatsApp" no bot main (ramo tel-internacional/find pula a autenticação) e como deveria ir ao menu de inativos
