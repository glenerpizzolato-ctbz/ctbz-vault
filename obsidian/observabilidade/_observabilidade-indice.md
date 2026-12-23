---
name: observabilidade-indice
description: "Índice das notas de observabilidade: mapa dos alertas do Grafana, regras de Experts e Canais com a cobertura por serviço e monitores do Uptime Kuma"
metadata:
  type: reference
tags:
  - observabilidade-indice
atualizado_em: 2026-12-23
---

# Observabilidade

O que está monitorado, onde o alerta avisa e o que está descoberto.

- [[grafana-alertas-experts-canais]] — **começar por aqui**: cobertura por serviço (Kuma, Grafana, Cloud Monitoring) e as 58 regras do time, com limiar, destino e disparos em 30 dias
- [[alertas-por-repositorio]] — um link por repositório para os alertas dele no Terraform, criados à mão, no Grafana e no Uptime Kuma
- [[grafana-mapa-alertas]] — as 3.013 regras da empresa por contact point e serviço, políticas de notificação e regras gerais pausadas
- [[visao-geral-poc-centralizador]] — o repositório que gera os dashboards e alertas da pasta `POC Centralizador`; como incluir um serviço
- [[uptime-kuma-monitores]] — os 225 monitores do Uptime Kuma por área e como refazer a lista pelo Mimir, sem login

## Relacionadas

- [[uptime-kuma-monitorar-servico]] — cadastrar um serviço no Kuma
- [[abertura-automatica-ip-grafana]] — como um alerta do Grafana abre IP
- [[limpeza-alertas-canais]] — alertas ruidosos já ajustados e como alterar regras
- [[deploy-saude-pos-deploy]] — conferir a saúde de um deploy pelo Cloud Monitoring
