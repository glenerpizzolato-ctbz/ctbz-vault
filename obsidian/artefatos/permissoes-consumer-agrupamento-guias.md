---
name: permissoes-consumer-agrupamento-guias
description: "Artefato comparando três cenários para limitar quais consumers do Kong chamam cada rota do microsservico-agrupamento-guias: hoje (antes do MR !107, Kong só com a ACL do serviço inteiro), Kong por rota e Kong + serviço (decorators do !107)"
metadata:
  type: reference
tags:
  - artefatos
  - microsservico-agrupamento-guias
  - kong
  - seguranca
link: https://claude.ai/artifact/9KxNLQDy4ECRzeD8uTxb99
arquivo: arquivos/permissoes-consumer-agrupamento-guias.html
slug_artefato: 436e9e68-7254-4a44-828b-96cc8f953818
criado_em: 2026-12-10
atualizado_em: 2026-12-10
retrato: "versão 1796927291-559b · kong-config (prd e dev) de 10/12/2026, logs do Kong de prd de 10/11 a 10/12/2026, MR !107 (commit afd8cf01) testado em dev"
---

# Permissões por consumer no agrupamento

Link: https://claude.ai/artifact/9KxNLQDy4ECRzeD8uTxb99 · cópia: [arquivos/permissoes-consumer-agrupamento-guias.html](arquivos/permissoes-consumer-agrupamento-guias.html)

## O que mostra

Três diagramas lado a lado (chamadores → Kong → serviço) mostrando onde o consumer fora da lista leva 403 em cada cenário, uma tabela de critérios (onde nega, rota esquecida, header forjado no cluster, teste no CI, onde se muda, renomeação, esforço) e uma leitura de cada opção.

## Conclusão

- **Hoje (antes do MR !107):** o Kong confere só a chave e a ACL do serviço inteiro; qualquer um dos 5 consumers lê o diagnóstico de qualquer CNPJ (o achado BOLA do Farol).
- **Proposta, Kong por rota:** rotas específicas com ACL própria no `kong-config` barram o consumer errado na entrada; sem teste no CI e rota nova esquecida cai na genérica, aberta aos 5.
- **Mais agressivo, Kong + serviço:** a proposta mais os decorators do MR !107; segunda trava com teste no CI, mas a lista em dois lugares. O usuário considera exagerado.
- O MR !107 sozinho é a trava só no serviço: se a escolha for Kong por rota, os decorators saem depois que as rotas do Kong estiverem no ar.
- Nenhum fecha a chamada direta no cluster: isso pede NetworkPolicy ou identidade de serviço.

## Quando atualizar

Se a decisão for tomada (B ou C), se o `kong-config` do serviço ganhar rotas por caminho, ou se entrar a NetworkPolicy.

## Relacionadas

- [[seguranca-farol-bfla-bola]]
- [[dependencias-microsservico-agrupamento-guias]]
- [[kong-prd-logs-formato]]
