---
name: permissao-por-consumer-no-kong
description: Quem (qual sistema/consumer) pode chamar cada rota é decidido no Kong, com rota e ACL por rota; o serviço expõe as rotas e não reimplementa allowlist de consumer
metadata:
  type: reference
tags:
  - padroes
  - kong
  - seguranca
  - autorizacao
decidido_em: 2026-12-10
---

# Permissão por consumer: no Kong, não no serviço

**Regra:** o serviço expõe as rotas; o Kong gerencia as permissões. Qual consumer (sistema chamador) pode chamar qual rota fica no `kong-config`, nunca em código ou config do serviço.

Decidido pelo usuário em 2026-12-10, depois de comparar três cenários (serviço, Kong, os dois) no achado BOLA do microsservico-agrupamento-guias: ter a mesma lista no serviço e no Kong foi considerado exagero (dupla manutenção, duas fontes da verdade). Comparativo em [[permissoes-consumer-agrupamento-guias]]; o MR que fazia a checagem no serviço (!107) foi revertido no !108.

## Como aplicar

- **No Kong (`kong-config/<amb>/...`)**: quando consumers diferentes precisam de rotas diferentes, criar **rotas específicas** (path + método) no serviço do Kong, cada uma com o plugin `acl` próprio e um grupo dedicado (ex: `microsservico-agrupamento-guias-diagnostico`), e dar o grupo só aos consumers que usam a rota. A rota genérica (`/<prefixo>`) fica só com o que é comum a todos.
- **No serviço**: não criar anotação, interceptor ou lista de consumers liberados (nada de ler `X-Consumer-Username` para decidir acesso). Regras de negócio da própria rota (ex: blackout e competência fixos no servidor, não controlados pelo cliente) continuam no serviço, porque não são permissão de chamador.
- **Rota nova**: ao criar rota no serviço que não deve ficar aberta a todos os consumers do grupo, abrir junto o MR no `kong-config` com a rota e a ACL; testar em dev com a chave de um consumer liberado (200) e de um não liberado (403).
- **Levantar consumidores antes**: pelos logs do Kong de prd (ver [[kong-prd-logs-formato]]) e pela nota `dependencias-<repo>.md`.

## Limites (o que o Kong não cobre)

- Chamada direta ao pod dentro do cluster (`*.svc.cluster.local`) não passa pelo Kong; fechar isso é NetworkPolicy ou identidade de serviço, fora deste padrão.
- O Kong sabe qual **sistema** chama, não qual **cliente final**. Conferir se o usuário final é dono do CNPJ/empresa é outro assunto (token do usuário, ver [[credenciais-separadas-infra-e-usuario]]).
- A regra no Kong não roda no CI do serviço: conferir em dev a cada mudança de rota ou de consumer.
