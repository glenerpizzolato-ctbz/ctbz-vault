---
name: 2026-12-16-sustentacao-casos-numero-internacional
description: "Aba Sustentação no admin: Caso 1 (número internacional) guiado do diagnóstico à alteração auditada, com ticket Zendesk, nota interna, PRC pronto e tutorial"
metadata:
  type: project
tags:
  - performance
titulo: "Sustentação guiada no admin: número internacional com auditoria imutável"
data: 2026-12-16
periodo: 2026QD3
categorias: [entrega, processo, qualidade]
impacto: medio
fontes: ["[[sustentacao-casos-numero-internacional]]", "[[auditoria]]"]
---

# Sustentação guiada: número internacional com auditoria

## Contexto

O cadastro de número internacional era feito pelo time de Canais (painel na ficha de opt-out), sem trilha ligada ao ticket nem regra de quando abrir PRC (PRD-182943).

## O que fiz

- Criei a seção Sustentação (casos para o atendimento) separada da Sustentação (Interno), com permissões de leitura e edição próprias.
- Implementei o Caso 1 em quatro etapas: análise automática (empresa, +55, número em outra empresa, já cadastrado, contrato inativo), confirmação com o cliente, revisão do antes e depois com ticket obrigatório e aplicação.
- Toda aplicação refaz a análise no servidor, confere o ticket na Zendesk, grava auditoria (também bloqueios e erros) com registro AUD-xxxxxx e deixa nota interna no ticket; os desvios terminam em orientação ou modelo de PRC pronto para copiar.
- Extraí o tutorial guiado da Comunicação pós-incidente para um componente compartilhado e o usei nas etapas.

## Resultado

- O atendimento passa a resolver o caso sem acionar Canais, e cada alteração fica rastreável até o ticket.
- 100% de cobertura no código novo (servidor e front), 5 commits na branch `feat/PRD-182943`.

## Evidências

- Jira PRD-182943; branch `feat/PRD-182943` no atendimento-canais-admin.
- [[sustentacao-casos-numero-internacional]]
