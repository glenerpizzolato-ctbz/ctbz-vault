---
name: bolt
description: "Bolt: agente de correção autônoma da CTBZ (time Plataforma IA). Analisa sozinho os PRDs de Defeito, ACR e Demanda Técnica e os PRCs abertos pelo @Bolt no Google Chat, e abre MR com a correção para revisão humana; painel, regras para abrir MR, como tratar a MR e onde falha"
metadata:
  type: reference
tags:
  - bots
  - bolt
  - ia
---

# Bolt

Agente de engenharia autônoma do time **Plataforma IA** (squad `inteligencia-artificial-processos`, código em `ctbz/inteligencia-artificial-processos/sdlc/bolt` e no monorepo `sdlc/processos`). Faz triagem, diagnóstico e correção automática de defeitos: lê o chamado, acha o repositório, junta evidência em logs e métricas, escreve a correção num ambiente isolado (sandbox, sem dado de prod), roda os testes e abre a MR. O dev deixa de implementar e passa a revisar. Guia oficial: https://outline.ctbz.com.br/doc/bolt-5NBYpe2tuk (lido em 30/11/2026).

## Quando roda

- Sozinho em todo PRD dos tipos **Defeito**, **ACR** (Análise de Causa raiz) e **Demanda Técnica**, sem ninguém acionar.
- PRC aberto pelo **@Bolt no Google Chat**: mencionar `@Bolt` com sintoma, comportamento esperado e algo pesquisável (erro, link, horário ou print, na mesma mensagem). Ele faz até duas perguntas, procura chamado parecido, mostra o rascunho e cria o PRC no "sim". Depois avisa na conversa as mudanças de status e comentários (7h às 20h). `@Bolt silenciar` / `@Bolt reativar` controlam os avisos.
- Pelo código também entram relatos de defeito pela interface do Heat e alertas do Grafana ([[heat]]).

## Resultado

- **MR** na branch `bolt/fix/<card>`, com rótulo `bolt` e os aprovadores do projeto. Nunca é mergeada sozinha.
- **Aguardando Decisão**: faltou informação (cliente, cenário, comportamento esperado). As perguntas ficam na página do card no painel; respondidas, pede-se nova análise.
- No card do Jira, até 3 comentários curtos (análise iniciada, concluída ou perguntas, MR aberta). Quem abriu o chamado recebe DM no Chat.

Painel: https://processos.ctbz.com.br/bolt/#esteira (filtrar por **Aguardando Decisão** para ver o que depende da squad). Ritual sugerido: olhar na daily ou no refinamento. APM/PM/TechOps/Bombeiro respondem as perguntas; o time técnico revisa a MR como a de um colega.

## Só abre MR quando

A correção é de código num único repositório; não há decisão de produto pendente; o card diz qual é o comportamento correto (ADR 055 "o card precisa dizer o que é certo", depois de MRs indevidas em PRD-158908, PRD-152417 e PRD-167918); a causa se sustenta em mais do que o texto do card (log, métrica, código); uma segunda análise independente concorda; e ninguém já está mexendo (MR citando o card, sub-task aberta). Card de trabalho planejado não vira correção (ADR 060, caso PRD-167538).

Motivos de não abrir que aparecem no painel: contexto insuficiente, só o texto do card como evidência, diagnóstico discorda, já corrigido, trabalho em andamento, escopo de vários passos (mais de um repositório) e verificação falhou (testes não passaram: fica só a branch para o time continuar).

## Recebi uma MR do Bolt

| Quero | Faço |
|---|---|
| Aceitar | Revisar e mergear |
| Ajuste | Comentar numa thread: uns 5 min depois do último comentário ele ajusta, responde e resolve |
| Conflito ou pipeline vermelha | Pedir na thread: ele rebaseia e tenta consertar |
| Recusar | Fechar a MR com o motivo escrito (ele aprende por repositório e time) |
| Requisito mudou | Editar ou comentar no card: ele segura a MR e reanalisa |

Sem testes no repositório, a MR avisa que não foi verificada.

## Na prática (experiência do time)

- No [[PRD-174011]] a hipótese do Bolt (controle em `FALHA` bloqueando reenvio) não se confirmou; no [[PRD-165484]] a MR `bolt/fix/prd-165484-a2` foi aproveitada com ajuste humano. Tratar o diagnóstico como hipótese a conferir.
- O time de Fiscal Impostos compila os resultados em https://outline.ctbz.com.br/doc/validacoes-bolt-Sivkl037Vm: vários em produção, mas falhas recorrentes de cobertura de testes, build quebrado, validações desnecessárias e regra de negócio ignorada (ex: flag28 no `contabilizei-impostos`).
- @Bolt demorando 1 a 3 min para responder depois de um tempo parado é normal; "Algo deu errado" = repetir em alguns minutos.

Dúvidas, sugestões ou caso em que errou: espaço "🙌 POC - Bolt" no Google Chat.
