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
atualizado_em: 2026-12-11
---

# Permissão por consumer: no Kong, não no serviço

**Regra:** o serviço expõe as rotas; o Kong gerencia as permissões. Qual consumer (sistema chamador) pode chamar qual rota fica no `kong-config`, nunca em código ou config do serviço.

Decidido pelo usuário em 2026-12-10, depois de comparar três cenários (serviço, Kong, os dois) no achado BOLA do microsservico-agrupamento-guias: ter a mesma lista no serviço e no Kong foi considerado exagero (dupla manutenção, duas fontes da verdade). Comparativo em [[permissoes-consumer-agrupamento-guias]]; o MR que fazia a checagem no serviço (!107) foi revertido no !108.

## Nunca um consumer totalmente liberado (2026-12-11)

Reforço da regra depois do levantamento do bots-api ([[bots-api-kong-permissoes]]): uma rota catch-all `/<servico>` com todos os métodos e **um grupo comum a todos os consumers** equivale a não ter ACL. No bots-api, os 10 consumers tinham o grupo `bots-api` e só 18 de 120 combinações consumer × grupo de rotas eram usadas. A partir daqui:

- Cada permissão é uma rota (paths + métodos) com grupo próprio (`<servico>-<permissao>`); leitura e escrita em grupos separados; rotas administrativas (configuração, cache, CRUD de painel) fora de consumer de máquina; rota sem uso fica sem rota no Kong (404).
- Consumer do Bruno (`bruno-<time>-to-<serviço>`, ex: `bruno-experts-to-bots-api`): existe em todos os ambientes, inclusive prd, e tem **sempre o grupo de todas as rotas com ACL** do serviço; toda rota nova ganha o grupo também nele. A apikey fica restrita ao time dono (decisão do Glener, 2026-12-15, PRD-182731). Outros consumers de ferramenta (testes automatizados etc.) só fora de prd.
- Serviço que já tem catch-all: separar em duas fases (rotas específicas convivendo com a antiga, observar o log do Kong, remover a antiga).
- A regra está também no `AGENTS.md` do `kong-config` (MR !717), nas instruções comuns de IA (dotfiles, seção "API gateway (Kong)") e no `AGENTS.md` do `gateway-kong` pessoal.

**Comunicado ao time:** o usuário relatou na daily de 11/12/2026 (11:00) vários achados do Farol desse tipo (ex: `hasRole` fail-open e rota `/bots-api` sem restrição no bots-api): o Farol está certo **em parte**, ao pedir permissões mais restritas, mas a restrição de qual sistema chama qual rota é feita **no Kong, não no serviço** (o serviço só valida o usuário final, pelo JWT na `/bff`).

## Como aplicar

- **No Kong (`kong-config/<amb>/...`)**: quando consumers diferentes precisam de rotas diferentes, criar **rotas específicas** (path + método) no serviço do Kong, cada uma com o plugin `acl` próprio e um grupo dedicado (ex: `microsservico-agrupamento-guias-diagnostico`), e dar o grupo só aos consumers que usam a rota. A rota genérica (`/<prefixo>`) fica só com o que é comum a todos.
- **No serviço**: não criar anotação, interceptor ou lista de consumers liberados (nada de ler `X-Consumer-Username` para decidir acesso). Regras de negócio da própria rota (ex: blackout e competência fixos no servidor, não controlados pelo cliente) continuam no serviço, porque não são permissão de chamador.
- **Rota nova**: ao criar rota no serviço que não deve ficar aberta a todos os consumers do grupo, abrir junto o MR no `kong-config` com a rota e a ACL; testar em dev com a chave de um consumer liberado (200) e de um não liberado (403).
- **Levantar consumidores antes**: pelos logs do Kong de prd (ver [[kong-prd-logs-formato]]) e pela nota `dependencias-<repo>.md`.

## Limites (o que o Kong não cobre)

- Chamada direta ao pod dentro do cluster (`*.svc.cluster.local`) não passa pelo Kong; fechar isso é NetworkPolicy ou identidade de serviço, fora deste padrão.
- O Kong sabe qual **sistema** chama, não qual **cliente final**. Conferir se o usuário final é dono do CNPJ/empresa é outro assunto (token do usuário, ver [[credenciais-separadas-infra-e-usuario]]).
- A regra no Kong não roda no CI do serviço: conferir em dev a cada mudança de rota ou de consumer.
