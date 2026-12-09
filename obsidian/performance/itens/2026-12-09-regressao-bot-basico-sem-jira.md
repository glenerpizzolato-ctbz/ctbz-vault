---
name: 2026-12-09-regressao-bot-basico-sem-jira
description: "Causa de um PRC de WhatsApp achada no log da Ultimate: regressão de 30/11 no reply Id Empresa Auth do bot main desvia cliente Básico sem Jira de abertura (empresas migradas) para o OTP com 'número não cadastrado'"
metadata:
  type: project
tags:
  - performance
titulo: "Regressão no bot main: Básico sem Jira de abertura recebendo 'número não cadastrado' (PRC-156728)"
data: 2026-12-09
periodo: 2026QD3
categorias: [incidente, outros-times, ia]
impacto: alto
fontes: ["[[PRD-181977 - Cliente Básico ativo recebe número não cadastrado no WhatsApp (sem Jira de abertura finalizado)]]", "[[prc-156728-basico-sem-jira-abertura]]"]
---

# Regressão no bot main: Básico sem Jira de abertura recebendo "número não cadastrado"

## Contexto

O PRC-156728 chegou como "plano sem WhatsApp": um cliente Básico com telefone correto não conseguia atendimento. Não havia playbook nem causa conhecida, e a primeira suspeita era o BSUID da Meta.

## O que fiz

- Com IA (Claude Code), descartei plano, cadastro e BSUID (autenticação, Sunshine, logs do gateway) e cheguei ao log da conversa na Ultimate, lido só pelas rotas internas de leitura do dashboard.
- Achei a regra: desde a edição de 30/11 no reply `Wpp Shared | Id Empresa Auth`, todo Básico com `statusJira` nulo vai para Id Ativacao → OTP.
- Provei que a regressão veio dessa edição: na conversa de 25/11 do mesmo cliente, o mesmo reply e os mesmos dados levaram ao fluxo normal; e, lendo uma a uma as conversas do mesmo perfil em 27/11 e 30/11, todas seguiram o fluxo normal até 10:19 de 30/11 e todas foram desviadas a partir de 10:58.
- Publiquei um BPMN com o antes e depois e as evidências, criei o playbook e propus a correção (desviar só com abertura em andamento).

## Resultado

- Causa de um problema que atinge empresas Básico migradas desde 30/11, estimada em cerca de 90 chamadas de OTP a mais por dia útil (de ~270 para ~360).
- Playbook e procedimento para ler logs da Ultimate por conversa, reaproveitáveis em outros PRCs do bot.

## Evidências

- [[PRD-181977 - Cliente Básico ativo recebe número não cadastrado no WhatsApp (sem Jira de abertura finalizado)]]
- [[prc-156728-basico-sem-jira-abertura]] (https://claude.ai/artifact/Vkp4yBhuXJYkRbvNnpvLuE)
- https://contabilizeicontabilidade.atlassian.net/browse/PRC-156728
