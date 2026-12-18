---
name: 2026-12-18-recategorizacao-template-agrupamento-utility
description: "Template de WhatsApp do aviso de guias do Experts recategorizado pela Meta de Marketing para Utility: economia estimada de ~R$ 5,1 mil/mês (~R$ 61 mil/ano, -89%)"
metadata:
  type: project
tags:
  - performance
titulo: "Aviso de guias do Experts recategorizado de Marketing para Utility na Meta (~R$ 61 mil/ano)"
data: 2026-12-18
periodo: 2026QD3
categorias: [qualidade, entrega]
impacto: alto
fontes: ["[[PRD-134632 - Meta não entrega mensagem - healthy ecosystem engagement (131049)]]", "[[2026-11-16-relatorio-notificacoes-dia-15]]"]
---

# Aviso de guias do Experts recategorizado de Marketing para Utility na Meta

- **Período:** 2026QD3 · **Categorias:** qualidade, entrega · **Impacto:** alto

## Contexto

O WhatsApp que avisa o cliente Experts de que as guias de imposto estão prontas (`experts_empacotamento_guias_impostosb`, enviado pelo `microsservico-agrupamento-guias`) foi reclassificado pela Meta, por conta própria, de Utility para **Marketing** (em 2026-11-11 já estava assim). Marketing custa ~9x mais por mensagem entregue e entra no limite dinâmico da Meta (erro `131049`), que pode barrar o aviso mesmo com o cliente esperando a guia. A oportunidade saiu da varredura do Opportunities do BahCode, a partir do playbook do `131049`.

## O que fiz

- Investiguei por que a mensagem era Marketing e criei o template novo `empacotamento_guias_experts_sn_default_v2` (nome do cliente após o "Olá", mesmos botões).
- A Meta o categorizou como Marketing de novo; pedi a re-análise da categoria (2026-12-17), que foi **aprovada como Utility** em 2026-12-18.
- Levantei o custo e a economia da troca: mensagens entregues por mês (último status `ENTREGUE`/`RESPONDIDA` no `mensagem_ativa`, BigQuery trusted) x preço por entregue (Marketing R$ 0,3217, Utility R$ 0,035).
- Medi a qualidade do nome do responsável em 12 meses (99,82% de 275 mil envios corretos, [[nome-whatsapp-agrupamento-experts|relatório]]) e implementei a troca com o primeiro nome normalizado e fallback seguro (MR !110 do microsservico-agrupamento-guias).

## Resultado

- **12 meses (jan–dez/2026)**: 212.856 mensagens entregues; R$ 68.475,78 como Marketing x R$ 7.449,96 como Utility = **R$ 61.025,82 de economia por ano (-89%)**, ~**R$ 5,1 mil/mês** (média de ~17,7 mil entregues/mês).
- É a estimativa *se* o ano todo fosse cobrado em cada categoria; o gasto real passado depende de quando a Meta reclassificou. Não conferido contra a fatura da Meta.
- Potencial extra mapeado: `exp_guias_diag_fatur_01` (~R$ 620/mês) e `bpm_empacotamento_guias_impostos` (~R$ 400–480/mês), se também estiverem em Marketing.
- Além do custo, tira o aviso de guia do limite de marketing (`131049`) e do risco de pausa do template.
- Próximo passo: trocar o envio no `microsservico-agrupamento-guias` para o template Utility e medir a categoria cobrada no dia 15 seguinte.

## Evidências

- Playbook: [[PRD-134632 - Meta não entrega mensagem - healthy ecosystem engagement (131049)]]
- Oportunidade "Recategorizar template de agrupamento de guias" no BahCode (tabela mês a mês do custo e da economia)
- Template na Meta: `empacotamento_guias_experts_sn_default_v2` (WABA 200488796490155, id 1442356454644669)
- MR !110: https://gitlab.com/ctbz/experts/atendimento-canais/microsservico-agrupamento-guias/-/merge_requests/110
