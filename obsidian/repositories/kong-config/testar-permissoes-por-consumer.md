---
name: testar-permissoes-por-consumer
description: "Como validar no Kong as permissões por consumer de um serviço do kong-config (sondas por rota e tráfego real no log), e as armadilhas: deploy de prd manual, x-kong-route-matched ausente em prd, log sem nome de rota"
metadata:
  type: reference
tags:
  - kong-config
  - kong
  - testes
  - seguranca
atualizado_em: 2026-12-14
---

# Testar as permissões por consumer no Kong

A skill `test-kong-consumer-permissions` (`~/ctbz-vault/skills/kong/tests/`) faz a regressão: `probe` (sondas por rota: sem chave → 401, chave inválida → 401, chave de um consumer → serviço ou 403 do Kong) e `logs` (tráfego real de cada consumer no log do Kong, classificado pelas rotas do YAML do `origin/master`, com o que o YAML novo negaria antes mesmo do deploy). Primeiro uso: [[PRD-182418]] (bots-api), evidência na sub-task PRD-182424.

## Armadilhas

- **O deploy de prd é manual**: no pipeline do `master`, `03-kong-config-deploy-prd` fica `manual` (o de dev e o de stg rodam sozinhos). Um merge não aplica nada em prd: conferir o job antes de dar como aplicado (`glab api "projects/ctbz%2Fdevops%2Frecursos%2Fkong-config/pipelines/<id>/jobs"`). Em 2026-12-14 o !718 estava em dev e não em prd.
- **`x-kong-route-matched`**: o Kong de dev manda esse header só quando a chamada chega ao serviço (não nos 401/403 dele). O de prd não manda nunca. Para saber a rota de um 401/403, simular pelo YAML.
- **Log do Kong sem nome de rota**: o JSON traz `consumer`, `method`, `uri`, `status`, `upstream_status`, `upstream_uri` e `request_id`. Bloqueio do Kong = 401/403/404 sem `upstream_status`. Namespace `kong-dev` em `contabilizei-dev-01` e `kong` em `contabilizei-prod-01`.
- **Chaves dos consumers**: ficam nas variáveis `DECK_*` do GitLab do kong-config, que só o DevOps lê (403). Para descobrir de qual consumer é uma chave, fazer uma chamada e buscar o `x-kong-request-id` dela no log (`jsonPayload.request_id`).
- **Roteamento**: regex (`~/...`) com `regex_priority` vence a catch-all de prefixo (`/bots-api`); entre prefixos vence o mais longo. Confirmado em dev: `contabilizei-agents` sem o grupo health leva 403 no `/bots-api/healthz`, apesar de ter o grupo da catch-all.
- **Linter reprova nome antigo de consumer**: o `validate_kong_config.py` exige `DECK_<USERNAME>` igual ao nome do consumer em todo arquivo tocado pelo MR, então um nome fora do padrão que já estava no arquivo bloqueia a mudança. Renomear o consumer e manter a variável preserva a chave: num Kong 3.8 local com banco, o `deck gateway sync` atualizou a credencial antes de apagar o consumer antigo, sem nenhum 401 (2026-12-23, kong-config !799).
- **Teste local sem deploy**: carregar o YAML num Kong em modo declarativo (`KONG_DATABASE=off`), sem o `path-prefix` (não vem na imagem OSS) e com `request-termination` no lugar do upstream, e sondar rota × chave.
