---
name: avisos-mensagens-cache-frio-grupos-guardioes
description: "Por que o seletor de grupos e guardiões do app Avisos e Mensagens dá erro só na primeira entrada: cache frio por pod no BasesService leva 48-60s, acima do limite do proxy do ZAF (~30s); a carga termina no back e a segunda entrada já acha o cache"
metadata:
  type: reference
tags:
  - atendimento-zendesk
  - zendeskapp-warnings-and-messages
  - armadilha
criado_em: 2026-12-07
---

# Erro na primeira entrada: cache frio de grupos e guardiões

**Sintoma:** no cadastro de regra de atendente do app [[_zendeskapp-warnings-and-messages-indice|Avisos e Mensagens]], carregar **Grupo de atendimento** ou **Guardião** dá erro na primeira entrada no app; entrando de novo, funciona.

**Causa (confirmada nos logs do Kong de prd, 2026-12-02 a 2026-12-07):**

- `GET .../criterios/{guardiao|grupo_atendimento}/valores` chama `BasesService.equipe()` (e `grupos()`), em `src/domain/zendeskapps/warnings-and-messages/alcance/bases.service.ts`. Sem cache, ele pagina **em sequência** `group_memberships` e `users` da API do Zendesk (até 200 páginas cada) e, para grupos, `/groups`.
- Com cache frio, a resposta sai em **48 a 60s** (status 200 no Kong); com cache quente, em **0,01 a 0,5s**. `cnae`, `natureza_juridica` e `plano` esperam a base de clientes do painel-assessor: 13 a 29s frios.
- O `client.request` seguro do ZAF passa pelo proxy do Zendesk, que corta a requisição em **~30s** (limite citado pela Developer Advocacy do Zendesk em fórum, não documentado na referência). O app mostra erro, mas o back continua a carga, que fica no cache por 10 min (`VALIDADE_BASE_MS`).
- O cache é **em memória, por pod**, e o `atendimento-zendesk-prd` tem 8 pods: cada pod frio repete os ~50s. Por isso o erro volta depois de um tempo (cache vencido ou requisição caindo num pod que ainda não carregou).

**Como conferir:** Cloud Logging em `contabilizei-prod-01`, `resource.labels.namespace_name="kong" AND jsonPayload.uri:"warnings-and-messages/criterios/"`, olhando `jsonPayload.request_time`.

**Caminhos de correção** (nenhum aplicado em 2026-12-07):

1. Pré-aquecer as bases no boot do pod (`onApplicationBootstrap`) e renovar em segundo plano antes de vencer (stale-while-revalidate): a requisição nunca espera a carga.
2. Paralelizar `group_memberships` e `users` (hoje em série) e evitar que `grupo_atendimento` espere a equipe inteira só para contar.
3. Cache compartilhado entre pods (Redis) ou ler das tabelas que a rotina de sincronização já grava (`agentes_zendesk` tem os grupos, mas não tem nome nem `active`).

## Opção 3 a fundo: ler das tabelas locais (análise de 2026-12-07)

Três tabelas, cada uma alimentada de um jeito (o app de transferência, `zendeskapps/transferencia/services/listar-agentes.service.ts`, já junta as três):

| Tabela | Conteúdo | Quem preenche | Atualização |
| --- | --- | --- | --- |
| `zendesk_grupos` | id do grupo no Zendesk, nome, canal, público | `SincronizarGrupoService` (página a página por Pub/Sub `atendimento-zendesk-rotina-sincronizacao-grupos`) | cronjob `sync-grupos-zendesk`, **sexta 04:00 UTC** (semanal), repo `ctbz_atendimento_geral_atendimento-zendesk-cronjob` |
| `zendesk_grupo_agentes` | id do usuário, nome, e-mail, `funcao` (agent/admin) | `SincronizarAgentesService` (`/api/v2/users?role[]=agent&role[]=admin`) | cronjob `sync-agentes-zendesk`, sexta 04:10 UTC (semanal) |
| `agentes_zendesk` | `id_agente`, `id_grupos_agentes[]`, capacidade, estado | eventos de agente do Zendesk (webhook de capacidade: grupos atualizados, inserido/removido do grupo) | tempo real, por evento; sem carga completa |

Números de prd (2026-12-07): 1089 grupos (167 com `[INATIVO]` no nome), 1449 agentes/admins com nome (13 com `funcao` `PLACEHOLDER_MIGRATION_FIX`), 1220 linhas em `agentes_zendesk` (820 com grupos; 699 atualizadas em dezembro). Dos **665 agentes com ticket atualizado nos últimos 7 dias**, só 1 não tem nome e todos têm linha com grupos; em 40 o grupo de algum ticket não está na lista (pode ser transferência ou remoção posterior, não necessariamente erro).

Lacunas em relação à API:
- Nenhuma tabela tem `active`/`suspended` nem `deleted`: os upserts nunca apagam, então agente desligado e grupo excluído continuam lá. Sem filtro, o seletor mostra ~1449 nomes em vez dos ativos.
- Os grupos do agente dependem de eventos: agente que não mudou de grupo desde que o webhook existe fica sem grupos (385 com nome e sem grupos, 245 com nome e sem linha, provavelmente inativos, não conferido).
- Nome e grupo novos só entram na sexta seguinte (sync semanal).

Como contornar: guardião = `zendesk_grupo_agentes` ∩ `agentes_zendesk` com grupos (≈817, perto dos ativos); grupos = `zendesk_grupos` sem `[INATIVO]`; gravar `active`/`suspended`/`deleted` na sincronização e remover quem sumiu; e sincronizar diariamente em vez de semanalmente.

Não chamar a API de prd do Zendesk para conferir (ver [[zendesk-sunco-prod-politica]]).

Regra geral: [[proxy-zaf-limite-30s]].

**Correção (opção 3a, 07/12/2026, atendimento-zendesk !297, draft):** `carregarEquipe()` e `carregarGrupos()` deixaram de chamar a API do Zendesk e leem as tabelas sincronizadas: guardiões = `agentes_zendesk` com `id_grupos_agentes` não vazio + `zendesk_grupo_agentes` com `funcao` em `agent`/`admin` (817 em prd, 205 em dev; a consulta roda em ~4 ms em prd), grupos = `zendesk_grupos` sem `[INATIVO]` (922 em prd). Interface e cache de 10 min iguais. Em dev, os 10 atendentes com ticket nos últimos 30 dias aparecem na lista. Artefato [[plano-api-avisos]] (seções 3 e 7) atualizado e publicado no html-share em 07/12/2026.

**Opção 3b (viável, não planejada):** decidido em 07/12/2026 não implementar por enquanto; fica registrada como caminho possível se a lista desatualizada incomodar. Seria: gravar ativo, suspenso e excluído na sincronização (`sincronizar-agentes.service.ts`, hoje só grava nome, e-mail e `funcao` em `zendesk_grupo_agentes`), remover das tabelas quem sumiu do Zendesk e passar os cronjobs `sync-grupos-zendesk` e `sync-agentes-zendesk` de semanal (sexta 04:00 UTC) para diário. Limitação enquanto isso: a lista de guardiões reflete a última sincronização semanal e pode trazer agente desligado que ainda tem grupo em `agentes_zendesk`.
