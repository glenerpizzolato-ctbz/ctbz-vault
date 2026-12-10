---
name: 2026-12-09-bola-consultas-agrupamento-guias
description: "Correção do achado BOLA (Farol P2) no microsservico-agrupamento-guias: consumidores levantados pelos logs do Kong e allowlist de consumer por rota, fail-closed, sem quebrar o bot nem o experts-service"
metadata:
  type: project
tags:
  - performance
titulo: "microsservico-agrupamento-guias: consultas por empresa restritas ao chamador certo (Farol P2, BOLA)"
data: 2026-12-09
periodo: 2026QD3
categorias: [seguranca]
impacto: medio
fontes: ["[[seguranca-farol-bfla-bola]]", "[[dependencias-microsservico-agrupamento-guias]]"]
---

# microsservico-agrupamento-guias: consultas por empresa restritas ao chamador certo (Farol P2, BOLA)

## Contexto

O Farol apontou BOLA/IDOR (A01/CWE-639): o diagnóstico de aumento de imposto e as consultas de guia/notificação devolviam dados de qualquer empresa trocando `cnpj`, `idEmpresa` ou `id`, para qualquer um dos 5 consumers do Kong com a ACL do serviço, e o cliente podia desligar as regras de negócio do diagnóstico. Ninguém sabia quem chamava as rotas (nenhum repositório as citava).

## O que fiz

- Levantei os chamadores reais pelos logs do Kong de prd (30 dias): diagnóstico só pelo bot (`bots-api`), consulta de notificação só pelo experts-service, `GET /guia/{id}` sem uso.
- Criei uma autorização por chamador reaproveitável (`@ConsumidoresPermitidos` + interceptor que lê o consumer que o Kong sobrescreve), fail-closed, com allowlist por rota e ambiente; fixei as regras do diagnóstico no servidor; removi a rota e a busca sem uso. Testes do interceptor e conferência do binding do YAML de cada perfil.
- Documentei consumidores, riscos residuais e próximo passo (o bot mandar o telefone para conferir o dono).

## Resultado

- Das 5 credenciais do Kong que consultavam qualquer empresa, cada rota passa a aceitar só a 1 que a usa; uma rota de exposição removida; 1166 testes passando. A base serve também para o achado de BFLA do mesmo serviço.
- 2026-12-10: revisão dos consumidores antes de liberar o MR achou o fluxo de retorno do ativo do dia 15 (Ultimate → bots-api por `externalId`, 1808 chamadas em 4 dias) que a correção quebraria; a busca foi mantida sem perder a correção, e a armadilha do formato de log do Kong ficou documentada em `infra/kong-prd-logs-formato`.

## Evidências

### Segurança

- MR !107 (draft): https://gitlab.com/ctbz/experts/atendimento-canais/microsservico-agrupamento-guias/-/merge_requests/107
- [[seguranca-farol-bfla-bola]]
