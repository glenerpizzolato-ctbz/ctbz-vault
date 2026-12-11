---
name: 2026-12-11-prevencao-prcs-opportunities
description: "Proposta de mudar o foco de PRC de resolver rápido para prevenir: três oportunidades mapeadas no Opportunities que eliminam PRCs recorrentes na origem"
metadata:
  type: project
tags:
  - performance
titulo: "Prevenção de PRCs: de resolver rápido para evitar que o chamado exista"
data: 2026-12-11
periodo: 2026QD3
categorias: [processo, lideranca]
impacto: medio
fontes: ["[[2026-11-05-opportunities-scan]]", "[[2026-12-01-email-atendimento-cadastro-duplicado-zendesk]]", "[[2026-08-24-playbooks-prc]]", "[[PRD-180493]]", "[[PRD-168944 - Cliente não quer receber pesquisa (CSAT e-ou NPS)]]"]
---

# Prevenção de PRCs: de resolver rápido para evitar que o chamado exista

- **Período:** 2026QD3 · **Categorias:** processo, lideranca · **Impacto:** medio

## Contexto

O esforço do time com PRCs estava todo em resolver rápido: playbooks por problema, skills de diagnóstico, comentários padrão. Os mesmos problemas continuavam voltando, porque a causa (cadastro, processo manual, falta de aviso ao atendimento) não era atacada. Levantei para o time a proposta de investigar formas de **evitar** PRCs, e não só de encerrá-los mais rápido.

## O que fiz

Usei a varredura do [[2026-11-05-opportunities-scan|Opportunities]] sobre os playbooks de PRC para mapear, com evidência, três oportunidades que tiram o chamado da origem:

1. **Detector e mesclagem assistida de contatos duplicados por telefone na Zendesk:** contatos com o mesmo telefone deixam ticket perdido e podem mandar notificação de WhatsApp com dados de outra empresa; hoje só se descobre quando o cliente reclama e o merge é manual. Proposta: job semanal que agrupa usuários pelos últimos 8 dígitos e uma tela na sustentação Zendesk do atendimento-canais-admin com quem é elegível ao merge e alerta para organização divergente ([[PRD-151519 - Cliente com mais de um contato cadastrado com mesmo telefone na zendesk|PRD-151519]] e [[PRD-103649 - Cliente recebe notificações WPP com dados de outra empresa|PRD-103649]]).
2. **Tela de descadastro de pesquisa (CSAT/NPS) no admin:** o PRC "Cliente não quer receber pesquisa" é o segundo mais recorrente (5 ocorrências), resolvido à mão em dois lugares (blocklist e opt-out por par telefone + CNPJ); no PRC-154915 dois pares ficaram de fora e a pesquisa foi enviada. Proposta: uma tela que grava blocklist e opt-out de todos os pares de uma vez e mostra se o pedido já foi tratado ([[PRD-168944 - Cliente não quer receber pesquisa (CSAT e-ou NPS)|PRD-168944]]).
3. **Validação de clientes sem e-mail por perfil duplicado na Zendesk:** conversas paralelas abertas pelo WhatsApp herdam o perfil sem e-mail e as respostas nunca viram e-mail, sem erro para o atendente; vira PRC crítico de "não recebo e-mails". Proposta: relatório periódico dos tickets de conversa paralela com solicitante sem e-mail e perfil irmão com e-mail, para corrigir antes da reclamação ([[PRD-180493]], [[2026-12-01-email-atendimento-cadastro-duplicado-zendesk]]).

## Resultado

- Mudança de abordagem levada ao time: PRC recorrente passa a ser tratado como sinal de causa a eliminar, não só como chamado a fechar.
- Três propostas priorizadas com evidência dos playbooks: 5 ocorrências do PRC de pesquisa e ~540 de 6.493 tickets de conversa paralela sem e-mail em menos de um mês (dados do momento do levantamento).
- Implementação ainda não feita: atualizar esta nota com os PRCs evitados quando alguma das três entrar em prod.

## Evidências

- Aba Opportunities do BahCode (itens marcados com estrela); [[2026-11-05-opportunities-scan]].
- Playbooks: [[PRD-151519 - Cliente com mais de um contato cadastrado com mesmo telefone na zendesk|PRD-151519]], [[PRD-103649 - Cliente recebe notificações WPP com dados de outra empresa|PRD-103649]], [[PRD-168944 - Cliente não quer receber pesquisa (CSAT e-ou NPS)|PRD-168944]], [[PRD-180493]].
- [[2026-08-24-playbooks-prc]] (base de playbooks que serviu de fonte).
