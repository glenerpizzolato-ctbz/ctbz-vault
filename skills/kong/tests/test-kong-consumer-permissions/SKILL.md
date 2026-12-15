---
name: test-kong-consumer-permissions
description: Roda (e ensina) a regressão das permissões por consumer de um serviço no Kong (kong-config), por padrão o bots-api - sondas ativas em cada rota (sem chave → 401, chave inválida → 401, chave de um consumer → chega ao serviço se ele tem o grupo, senão 403 do Kong, path não mapeado → catch-all ou 404) e regressão pelo log do Kong com o tráfego real de todos os consumers (bloqueios do Kong, chamadas que o YAML do origin/master negaria, chamadas ainda na rota catch-all, upstream_uri com o prefixo). Gera o relatório em Markdown para a evidência no Jira. Use quando o usuário pedir para testar/validar/fazer regressão das rotas ou consumers de um serviço no Kong, conferir se todos os consumidores seguem funcionando depois de um deploy do kong-config, ou checar se um YAML novo quebraria alguém antes de aplicar em prd.
argument-hint: "[ambiente: dev|prd] [serviço, ex: bots-api] [desde, ex: 2026-12-11T21:13:00Z]"
---

# Regressão das permissões por consumer no Kong

Valida o padrão `padroes/permissao-por-consumer-no-kong.md` do vault (uma rota por permissão, cada consumer só com os grupos que usa) de um serviço do `kong-config`. O YAML vem do `origin/master` de `~/repositories/kong-config` (`<env>/**/<serviço>/<serviço>.yml`), então a skill compara o que está no repositório com o que o Kong faz. Contexto do bots-api: `artefatos/bots-api-kong-permissoes.md` e `repositories/kong-config/` no vault.

```sh
S=~/ctbz-vault/skills/kong/tests/test-kong-consumer-permissions/scripts/kong_consumers.py
python3 $S selftest                                   # roteamento simulado e geração das sondas
python3 $S probe --env dev                            # sondas ativas
python3 $S logs  --env prd --since <ISO do deploy>    # tráfego real de todos os consumers
python3 $S logs  --env prd --file <YAML do MR> --since <ISO antigo> --writes-only --exclude-uri /warmup --exclude-uri /survey-csat
                                                      # escritas raras na janela inteira de retenção, contra o YAML do MR
```

Relatórios em `~/Downloads/skills/test-kong-consumer-permissions/<data>-<serviço>-<env>-{probe,logs}.md` (prontos para colar no Jira).

## Passos

1. **Horário do deploy**: o deploy de cada ambiente é um job do pipeline do `master` (`03-kong-config-deploy-<env>`). O de prd é **manual**: conferir se rodou antes de dar o prd como aplicado: `glab api "projects/ctbz%2Fdevops%2Frecursos%2Fkong-config/pipelines/<id>/jobs"`. Usar o `finished_at` do job como `--since` do `logs`.
2. **`probe`** no ambiente: para cada rota do serviço manda, sem chave, com chave inválida e com a chave de um consumer, uma requisição que casa com ela. O path sai do próprio YAML (regex com `[^/]+` → `regressao`, grupos opcionais removidos) e o script confere que o roteamento simulado leva à rota certa antes de enviar. O dono da chave é descoberto pelo `request_id` no log do Kong (ou `--consumer`).
   - Só leitura: GET/HEAD com chave chegam ao serviço; escrita com chave só é enviada quando o esperado é o 403 do Kong (não chega ao serviço) e **nunca em prd**. Sem chave e com chave inválida o Kong barra antes, então valem para todas as rotas.
   - "Chegou ao serviço" = resposta com `x-kong-upstream-latency`. O 404 do serviço (`Route GET:/... not found`) com o path já sem o prefixo também prova que o `path-prefix` funcionou.
3. **`logs`** no ambiente: lê o log do Kong (projeto `contabilizei-<dev-01|prod-01>`, namespace `kong-dev`/`kong`) desde o deploy, simula a rota de cada chamada pelo YAML e monta por consumer: 2xx/3xx, 4xx e 5xx do serviço, 401/403/404 do Kong, **previsto-403** (o que o YAML do `origin/master` nega) e as chamadas que ainda caem na catch-all (viram 404 quando ela sair). Antes do deploy de prd, `previsto-403 = 0` diz que o YAML novo não quebra ninguém. Depois do deploy, `kong-403` tem que ser igual ao `previsto-403` e ficar em 0 para os consumers reais.
   - **Antes do deploy de um MR**, passar o YAML da worktree com `--file` (senão o script lê o `origin/master`, que ainda não tem a mudança).
   - **Escritas raras** (telas administrativas, kill switch): a janela de 24 h, e até a de dias, não pega. Rodar também com `--writes-only` desde o início da retenção, tirando com `--exclude-uri` as rotas de escrita de alto volume (no bots-api, `/warmup` do Pub/Sub e `/survey-csat` da Ultimate), senão o limite de 50 mil trunca a janela nas mais recentes.
   - **Conferir o código dos consumers**: o log só mostra o que foi chamado na janela. Antes de remover uma catch-all, ler o `Consumido por` da nota `repositories/<serviço>/dependencias-<serviço>.md` e procurar no repositório de cada consumer as chamadas ao serviço (método e path), criando rota para toda escrita que existir no código, mesmo sem tráfego no log.
4. **Matriz completa (bots-api)**: `python3 scripts/bots_api_matrix.py <env> <consumer dono da chave> <sha do merge>` pega todos os `method`/`url` do código do bots-api (sem `/bff`), simula cada um contra o YAML antes e depois do merge (mostra o que saiu da catch-all) e sonda ao vivo com e sem chave: sem rota → 404 do Kong, rota sem o grupo → 403, rota com o grupo → chega ao serviço (só GET; escrita nunca vai ao serviço, e em prd nada de escrita). Gera também a tabela consumer × rota. É a evidência de "rota geral removida" que o `probe` (uma sonda por rota) não dá.
5. **Evidência**: comentar na sub-task de testes do card os dois relatórios (resumo + tabelas) e o veredito.

## Credencial

- Nunca exibir chaves. Elas ficam nas variáveis `DECK_*` do GitLab do `kong-config`, que só o DevOps lê (403 para os demais).
- bots-api: o script lê `DECK_BRUNO_EXPERTS_TO_BOTS_API_dev`/`_prod` de `~/repositories/bots-api/docs/bruno/.env`. **Em 2026-12-14 os dois valores eram a chave do `contabilizei-agents-to-bots-api`**, não a do `bruno-experts` (o script mostra o dono no relatório). Isso serve para o teste (consumer com grupos limitados → testa 200 e 403), mas a coleção usa a credencial de outro sistema.
- Outro serviço: `--key-file <.env> --key-var <VAR>`; sem chave, o `probe` roda só os casos sem chave e chave inválida.

## Armadilhas

- O Kong só manda `x-kong-route-matched` quando a chamada chega ao serviço, e o **de prd não manda nunca**: nos 401/403 do Kong a rota do relatório é a simulada. Um 403 com a chave de um consumer que tem o grupo da catch-all prova que a rota nova casou (a catch-all deixaria passar).
- O log do Kong não traz o nome da rota, só `uri`, `method`, `status`, `upstream_status`, `upstream_uri` e `consumer`: bloqueio do Kong = `status` 401/403/404 sem `upstream_status`.
- prd tem ~5 mil chamadas S2S por dia no bots-api (Ultimate e Pub/Sub): o `logs` de 3 dias leva ~2 min; o limite padrão é 50 mil (o relatório avisa quando trunca).
- **Retenção do log do Kong**: em 2026-12-15, o log mais antigo do bots-api no Kong de prd era de 2026-11-25 (~20 dias). Um `--since` mais antigo não falha, só não traz nada antes disso: escrever no relatório a janela real, não a pedida.
- **Caso real (PRD-182731, 2026-12-15)**: o `logs` com 14.144 chamadas não mostrou nenhuma dependência da catch-all do bots-api, mas o `aida-back` grava e remove exceções de horário (`POST /business-hours/overrides`, `DELETE .../overrides/:id`, tela do supervisor) e só foi achado na revisão do MR, pelo código. Nem o `--writes-only` desde 25/11 pegou essas chamadas: o código é a única fonte para uso raro.
- **Sem catch-all, path não mapeado não identifica a chave**: o Kong responde 404 antes da autenticação e o log não traz `consumer`. O `probe` descobre o dono da chave por uma rota com key-auth (até 2026-12-15 usava `/<prefixo>/__regressao__`, que só funcionava com a catch-all).
- A Azion barra User-Agent `Python-urllib` com 403 em HTML: o script manda `curl/8.5.0`.
