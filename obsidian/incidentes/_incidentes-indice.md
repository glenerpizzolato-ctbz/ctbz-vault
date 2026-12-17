---
name: incidentes-indice
description: "Índice das notas sobre gestão de incidentes (projeto IP no Jira, post-mortem no Outline)"
metadata:
  type: reference
tags:
  - incidentes-indice
---

# Incidentes

- [[processo-incidentes-ip]] — onde vai o relato (descrição), post-mortem só em severidade Crítico/Grave, template de post-mortem do Outline (QD3), campos obrigatórios da transição Resolver e automação de Plano de Ação
- [[abertura-automatica-ip-grafana]] — como um alerta do Grafana vira IP (contact point opsgenie → JSM Ops; só P1/P2 abre IP), quais contact points abrem IP, por que os alertas da Ultimate não abriram o IP-4361 e quem é o responsável (Gabriel Egydio)
- [[proposta-ajuste-alerta-ultimate-ip]] — qual alerta da Ultimate abre IP automático: dados de 40 dias, decisão de 09/11/2026 (3+ bots com Technical error ou soma ≥100 em 5 min) e as duas regras criadas no Grafana (validadas sem prioridade e com P1 desde 16/11/2026)
- [[alerta-webhook-ultimate-scanner]] — causa do alerta diário "Webhook Ultimate respondendo erro" (20h–21h30, valor 82): scanner externo na URL antiga do ultimateai-webhook, de 30/09 a 25/10/2026, que parou sozinho
- [[limpeza-alertas-canais]] — limpeza dos alertas ruidosos de Canais (out–nov/2026): critério, tabela do que foi ajustado (email-service, Pub/Sub experts-prd, Ultimate IP, agregador de conversa), pendentes e como alterar regras do Grafana
- [[alerta-pubsub-unacked-falso-positivo]] — alerta "Pub/Sub Unacked messages" do Cloud Monitoring (experts-prd) dispara falso-positivo nas rajadas do processar-guia-imposto (média de 2h > 100; "116.733" = 116,7); proposta de idade da mensagem > 15 min e casos reais em 30 dias
- [[causa-raiz-zendesk-ai-agents-2026-11-03]] — causa raiz da Zendesk para a queda dos AI Agents em 03/11/2026 (IP-4361): rotação de segredo que não propagou, HTTP 401 entre serviços, recuperação por região
- [[queda-429-instancia-unica-2026-12-07]] — atendimento-canais-admin fora em 07/12/2026: 429 'no available instance' com max 1 instância no Cloud Run e importação por agente travando a CPU
- [[crm-web-401-openchoreo-2026-12-11]] — queda geral dos chatbots e apps do Zendesk em 11/12/2026 (13:49–14:32 BRT) por regra de WAF (crm-web respondendo 401); levantamento de clientes impactados (bot e apps); como diagnosticar pelo Kong e pelo request log do App Engine
- [[experts-nfs-sem-banco-egress-2026-12-17]] — experts-nfs sem banco em prd em 17/12/2026 (14:39–14:56 BRT) pelo egress ALL_TRAFFIC da PRD-183049: conector do Cloud SQL falhou no boot e o `prisma` ficou nulo sem retry; 2.589 respostas 500, reprocessados × perdidos (DLQ sem assinatura), situação por chamador e ações
