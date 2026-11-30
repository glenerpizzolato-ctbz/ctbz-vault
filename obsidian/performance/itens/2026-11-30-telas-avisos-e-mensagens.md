---
name: 2026-11-30-telas-avisos-e-mensagens
description: "Telas do Cadastro de Avisos e Mensagens no app Zendesk: conferência e ajuste ao design system da Contabilizei em MRs encadeados e testes E2E com 70 cenários em três ambientes, que acharam 4 defeitos antes do uso real (um de prioridade alta)"
metadata:
  type: project
tags:
  - performance
titulo: "Telas do Cadastro de Avisos e Mensagens: conformidade com o design system e E2E"
data: 2026-11-30
periodo: 2026QD3
categorias: [entrega, qualidade, ia]
impacto: alto
fontes: ["[[PRD-179460]]", "[[plano-testes-e2e-telas]]", "[[telas-e-design-system]]"]
---

# Telas do Cadastro de Avisos e Mensagens

## Contexto

Este é o lado da tela do épico PRD-164638, o app Zendesk em que a operação cadastra recados para o cliente ou o atendente. A API ficou no PRD-179459 ([[2026-11-27-api-avisos-e-mensagens]]). A tela precisava seguir o design system da Contabilizei e ser validada de ponta a ponta antes do uso.

## O que fiz

- Conferi a implementação contra o design system documentado no vault (tokens do Sentinela e padrão visual dos apps de referência). Achei 7 desvios: um bug no botão de link, campos copiados em 6 lugares e já divergentes, select sem chevron, tabela inconsistente, títulos, modais e cartões.
- Corrigi os desvios com IA (Claude Code) em 3 MRs encadeados sobre o MR das telas (!5 a !8). Cada MR tem a sua sub-task e a sua task no BahCode. Tratei as threads de revisão (fila de alcance sem furo, cache com validade, contrato dos modais, menu aberto).
- Destravei o Sonar sem baixar o gate:
  - corrigi o que tinha correção;
  - isolei o código sem correção possível e registrei exceções justificadas, por regra e por arquivo;
  - diagnostiquei a falha de pipeline por bump de versão (pnpm com 401), registrada no vault.
- Montei o plano de testes E2E (PRD-180244) com 70 cenários e executei em três rodadas:
  - testes automatizados;
  - app local com a API falsa;
  - Zendesk de dev pelo Chrome, com troca real de grupos e ponta a ponta pela consulta por ticket da API.

## Resultado

- 4 MRs mergeados com pipeline verde. 144 testes, cobertura de 97% de linhas e 91% de branches.
- E2E com 55 cenários aprovados e 4 defeitos achados antes do uso real:
  - DT4, de prioridade alta: dentro do Zendesk as mensagens de erro da API não chegavam à tela, e os testes automatizados não pegavam;
  - processo de abertura de 16 dígitos recusado;
  - busca por guardião e critério que não acha pelo nome;
  - concordância no resumo do alcance.
- Também ficou registrada a Certificadora fora da tela. Evidências (53 arquivos) anexadas ao card.

## Evidências

- [[PRD-179460]], [[plano-testes-e2e-telas]], [[telas-e-design-system]]
- Card de teste: https://contabilizeicontabilidade.atlassian.net/browse/PRD-180244
- MRs: https://gitlab.com/ctbz/atendimento/geral/zendeskapp-warnings-and-messages/-/merge_requests/5 a /8
