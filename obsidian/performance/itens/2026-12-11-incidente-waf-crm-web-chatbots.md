---
name: 2026-12-11-incidente-waf-crm-web-chatbots
description: "Queda geral dos chatbots de WhatsApp e dos apps do Zendesk por uma regra de WAF no crm-web: diagnóstico pelo nosso lado e levantamento das 302 conversas travadas, com a API que falhou em cada uma"
metadata:
  type: project
tags:
  - performance
titulo: "Incidente de WAF no crm-web: diagnóstico e levantamento das conversas travadas nos chatbots"
data: 2026-12-11
periodo: 2026QD3
categorias:
  - incidente
  - ia
impacto: alto
fontes:
  - "[[crm-web-401-openchoreo-2026-12-11]]"
  - "[[eventos-de-erro-ultimate]]"
  - "[[monitor-mensagens-sistema-indisponivel]]"
  - "[[trilha-chamadas-bot-load-balancer]]"
  - "[[logs-conversa-ultimate]]"
---

# Incidente de WAF no crm-web: diagnóstico e levantamento das conversas travadas nos chatbots

- **Período:** 2026QD3 · **Categorias:** incidente, ia · **Impacto:** alto

## Contexto

Em 2026-12-11, das 13:49 às 14:33 BRT, os chatbots de WhatsApp (Ultimate) passaram a responder "Sistema temporariamente indisponível" e os apps do Zendesk dos agentes ficaram sem os dados do cliente. A Zendesk não tinha incidente aberto, e a dúvida inicial era se o problema era da plataforma ou nosso. A causa, confirmada depois pelo time responsável, foi uma regra de WAF adicionada que fazia o crm-web responder 401 nas rotas `/crm/rest/auth/*`.

## O que fiz

- **Descartei a Zendesk em minutos**: zero `Technical Error` no `ultimateai-webhook`, contra ~2.100 em 30 min no incidente da Zendesk de 03/11.
- **Localizei a falha do nosso lado**: pelos logs do Kong e do App Engine, mostrei que o próprio crm-web respondia 401 (`upstream_status=401`, a apikey passava no gateway), com o minuto de início (16:49Z), a taxa (~97% de 401 em todos os consumidores do atendimento) e o momento em que voltou ao normal. Também validei que a correção resolveu: o crm-web e as nossas APIs voltaram a 200, e os erros que o Grafana ainda mostrava eram residuais.
- **Levantei os clientes impactados com Claude Code**, cruzando quatro fontes de log: load balancer (sessões do bot e chamadas da Ultimate pelos IPs dela), Kong, os workers do atendimento-zendesk e as mensagens que o bot enviou (linhas `NotificarAgente*` e o monitor de mensagens de erro). Para não depender de um único texto, comparei todas as mensagens do bot na janela com o mesmo horário do dia anterior e achei também o desvio de fluxo "Seu plano não possui atendimento via WhatsApp". Liguei cada conversa à API que falhou e separei o que era do bot e o que era dos apps dos agentes.
- **Entreguei a planilha** das conversas travadas no Google Sheets, compartilhada com o time, com telefone, conversa, tickets, grupos, mensagem recebida, API e status, link do log da Ultimate e dos tickets. A planilha foi conferida célula por célula contra os dados de origem.

## Resultado

- **302 conversas travadas (301 telefones)** no bot, 67 delas com ticket. 298 receberam "Sistema temporariamente indisponível" e 4 caíram no desvio de plano. A falha em quase todas foi o POST de identificação do cliente no crm-web (`buscar-por-telefone`, 401).
- **Apps do Zendesk**: cerca de 1.680 empresas e 1.800 tickets em que o agente ficou sem os dados do cliente.
- **Janela do incidente precisa** (13:49 a 14:30/14:33 BRT) para o relato e o post-mortem.
- **Método documentado no vault para reaproveitar em outros incidentes**: comparar com o dia anterior, quais IPs e rotas são do bot e quais são dos apps, ligar conversa e falha pelo horário e as armadilhas (telefone com e sem o 9º dígito, erros residuais depois da correção).

## Evidências

- [[crm-web-401-openchoreo-2026-12-11]] — linha do tempo, causa, consultas de diagnóstico e método do levantamento
- Planilha "Conversas travadas" no Google Sheets (link na nota do incidente), compartilhada com o time
- Painel do Grafana "Canais • UltimateAI" (`ultimateai-jornada`)
