---
name: report-grouping-notifications-bq
description: Gera, pelo BigQuery (sem proxy nem acesso ao Postgres), o relatório das notificações do agrupamento de guias em PRODUÇÃO da rodada do dia 15 - por segmento (Experts Simples, Experts LP, BP LP) e canal (e-mail, WhatsApp), quantos deveriam receber, quantos receberam, o que ficou em trânsito, sem notificação ou com falha, os erros do WhatsApp ativo por motivo e o resultado do agrupamento, comparado com a competência anterior. Só roda no dia 16, porque a trusted do BigQuery é D-1 (foto do fim do dia 15). Só leitura. Use quando o usuário pedir o relatório/fechamento das notificações do agrupamento ou do dia 15 pelo BigQuery, ou não tiver acesso aos bancos de prd.
argument-hint: "[competencia AAAAMM] [csv]"
---

# Relatório das notificações do agrupamento de guias (BigQuery)

Versão BigQuery da skill `report-grouping-notifications` (que lê o Postgres de prd pelos proxies). Mesmas métricas, mas a fonte são as tabelas *trusted* do CDC (Datastream + dbt), que só são atualizadas uma vez por dia.

## Só no dia 16

As tabelas *trusted* são recarregadas pelo dbt **todo dia às 03:00 UTC (00:00 BRT)**, com o que o Datastream gravou até ~15 min antes. Então o BigQuery tem, no dia 16, a **foto do fim do dia 15**, depois de todas as rodadas do dia 15. Antes disso falta parte do dia 15. Depois, a foto já mistura as rodadas de reenvio dos dias 16 a 19.

- Se hoje (America/Sao_Paulo) não for dia 16, **não gerar**: avisar o usuário e parar. Para outro dia, usar a skill `report-grouping-notifications` (Postgres, tempo real).
- Conferir também se a carga do dia rodou (passo 2). Se não, avisar e não gerar.
- A competência é o mês anterior ao do dia 16 (16/12/2026 → `202611`). A competência anterior entra só para comparar.

## Pré-requisitos

- `bq` (Google Cloud SDK) autenticado (`gcloud auth login`) com leitura (`roles/bigquery.dataViewer`) em `contabilizei-data` e `contabilizei-dataflow`, e permissão para rodar jobs (`roles/bigquery.jobUser`) em `contabilizei-dataflow`. Se der `Access Denied`, pedir a liberação ao SecOps.
- Custo: cada query lê ~1,4 GB (≈ US$ 0,01 on-demand); o relatório inteiro fica em torno de US$ 0,05 (estimativa).

## Fontes

| Dado | Tabela |
| --- | --- |
| Grupos (agrupamento) e status | `contabilizei-data.cloudsql_atendimento_canais_prd_atendimento_canais_ms_agrupamento_guias_trusted.grupo_guia` |
| Notificações (e-mail e WhatsApp) | `…_ms_agrupamento_guias_trusted.controle_notificacao` |
| WhatsApp ativo | `contabilizei-data.cloudsql_contabilizei_crm_atendimento_zendesk_atendimento_zendesk_trusted.mensagem_ativa_atendimento_zendesk` (é a `mensagem_ativa`, com outro nome) e `…mensagem_ativa_status` |
| Plano e regime da empresa | `contabilizei-dataflow.saude_empresa.empresa` (snapshot mensal) |

Armadilhas:

- **O `grupo_guia` do BigQuery não tem `plano_pagamento_empresa` nem `regime_tributario`**: as colunas foram criadas no Postgres depois do início do CDC e não entraram no stream. O segmento vem do `saude_empresa.empresa`, pelo CNPJ, no snapshot mais recente até a competência. O plano pode ter mudado depois do agrupamento, então os totais por segmento diferem ~1% dos do Postgres (em 202611: Exp SN 19.578 x 19.752, Exp LP 3.508 x 3.505, BP LP 1.911 x 1.902). O total geral bate.
- O vínculo do WhatsApp é `controle_notificacao.external_id = mensagem_ativa.id_message_broker`, com o autor `microsservico-agrupamento-guias`. Quando o `agrupamento-guias-service` assumir as notificações, trocar o autor e as tabelas de notificação.
- O erro `telefone invalido:+55…` do ativo traz o telefone: a query mascara. **Nunca levar e-mail nem telefone para as saídas** (as tabelas têm PII: `contato`, `email`, `celular`).

## Regras de negócio

- **Segmentos:** Experts (`EXPERT_ESSENCIAL`, `EXPERT_PRO`) Simples = `EXP_SN`, Lucro Presumido = `EXP_LP`; BP (`BASICO`, `AVANCADO`, `PREMIUM`, `MULTIBENEFICIOS`) LP = `BP_LP`. BP Simples (`BP_SN`) não tem notificação.
- **Elegível:** grupo em `SUCESSO_AGRUPAMENTO` nos 3 segmentos; no WhatsApp, o BP LP `BASICO` fica de fora.
- **Status da notificação** (último por grupo e canal): `SUCESSO`, `FALHA` (motivo `ERRO_CALLBACK_ENVIO_*`), `DADOS_INCOMPLETO` (sem contato), `AGUARDANDO_NOTIFICACAO`; sem linha = não notificado.
- **WhatsApp, pelo último status do ativo:** entregue = `ENTREGUE` + `RESPONDIDA`; em trânsito = `PROCESSANDO`, `AGENDADA`, `SOLICITADA`, `ENVIADA` (o ativo só envia em dia útil, das 9h às 19h); `ERRO`; `BLOQUEADA_OPTOUT`.
- **Crons de reenvio (dias 15 a 19, BRT):** e-mail Exp SN 3h/12h, BP LP 4h/13h, Exp LP 5h/14h; WhatsApp Exp SN e Exp LP 9h/15h, BP LP 10h. Quem ficou sem notificação no dia 15 ainda é pego por elas até o dia 19. Depois disso, só com disparo manual.

## Passos

1. Conferir a data: `TZ=America/Sao_Paulo date +%d` precisa dar `16`. Se não, parar (ver "Só no dia 16").
2. Conferir se a carga do dia rodou: a `last_modified` das tabelas tem que ser de hoje, depois das 03:00 UTC.

   ```sh
   bq query --project_id=contabilizei-dataflow --use_legacy_sql=false --format=pretty '
   SELECT table_id, TIMESTAMP_MILLIS(last_modified_time) AS atualizada_em
   FROM `contabilizei-data.cloudsql_atendimento_canais_prd_atendimento_canais_ms_agrupamento_guias_trusted.__TABLES__`
   WHERE table_id IN ("grupo_guia", "controle_notificacao")'
   ```

3. Gravar o bloco comum (CTEs) num arquivo temporário e definir o atalho `Q`. A competência vai no parâmetro `@c`.

   ```sh
   D=$(mktemp -d)
   cat > "$D/base.sql" <<'SQL'
   WITH e AS (
     SELECT cnpj, plano, regime_tributario FROM `contabilizei-dataflow.saude_empresa.empresa`
     WHERE periodo <= @c QUALIFY ROW_NUMBER() OVER (PARTITION BY cnpj ORDER BY periodo DESC) = 1
   ),
   g AS (
     SELECT g.id, g.cnpj, g.status, e.plano,
       CASE
         WHEN e.plano IN ('EXPERT_ESSENCIAL','EXPERT_PRO') AND e.regime_tributario = 'LUCRO_PRESUMIDO' THEN 'EXP_LP'
         WHEN e.plano IN ('EXPERT_ESSENCIAL','EXPERT_PRO') THEN 'EXP_SN'
         WHEN e.plano IN ('BASICO','AVANCADO','PREMIUM','MULTIBENEFICIOS') AND e.regime_tributario = 'LUCRO_PRESUMIDO' THEN 'BP_LP'
         WHEN e.plano IN ('BASICO','AVANCADO','PREMIUM','MULTIBENEFICIOS') THEN 'BP_SN'
         ELSE 'SEM_PLANO' END AS seg
     FROM `contabilizei-data.cloudsql_atendimento_canais_prd_atendimento_canais_ms_agrupamento_guias_trusted.grupo_guia` g
     LEFT JOIN e USING (cnpj)
     WHERE g.periodo_apuracao = @c
   ),
   u AS (
     SELECT cn.grupo_guia_id, cn.tipo_notificacao, cn.status, cn.motivo, cn.external_id
     FROM `contabilizei-data.cloudsql_atendimento_canais_prd_atendimento_canais_ms_agrupamento_guias_trusted.controle_notificacao` cn
     WHERE cn.grupo_guia_id IN (SELECT id FROM g)
     QUALIFY ROW_NUMBER() OVER (PARTITION BY cn.grupo_guia_id, cn.tipo_notificacao ORDER BY cn.created_at DESC, cn.id DESC) = 1
   ),
   el AS (
     SELECT g.*, canal FROM g CROSS JOIN UNNEST(['EMAIL','WHATSAPP']) AS canal
     WHERE g.status = 'SUCESSO_AGRUPAMENTO' AND g.seg IN ('EXP_SN','EXP_LP','BP_LP')
       AND NOT (canal = 'WHATSAPP' AND g.seg = 'BP_LP' AND g.plano = 'BASICO')
   ),
   m AS (
     SELECT id, id_message_broker, template
     FROM `contabilizei-data.cloudsql_contabilizei_crm_atendimento_zendesk_atendimento_zendesk_trusted.mensagem_ativa_atendimento_zendesk`
     WHERE autor = 'microsservico-agrupamento-guias'
       AND criado_em >= TIMESTAMP(DATE_ADD(PARSE_DATE('%Y%m', CAST(@c AS STRING)), INTERVAL 1 MONTH))
     QUALIFY ROW_NUMBER() OVER (PARTITION BY id_message_broker ORDER BY criado_em DESC) = 1
   ),
   a AS (
     SELECT m.id_message_broker, m.template, s.status, s.erro
     FROM m LEFT JOIN `contabilizei-data.cloudsql_contabilizei_crm_atendimento_zendesk_atendimento_zendesk_trusted.mensagem_ativa_status` s ON s.id_mensagem = m.id
     QUALIFY ROW_NUMBER() OVER (PARTITION BY m.id ORDER BY s.created_at DESC, s.id DESC) = 1
   )
   SQL
   # uso: Q <competencia> <arquivo-ou-heredoc com o SELECT final> [formato: pretty|csv]
   Q() { cat "$D/base.sql" - | bq query --project_id=contabilizei-dataflow --use_legacy_sql=false --format="${2:-pretty}" --max_rows=100000 --parameter="c:INT64:$1"; }
   C=$(TZ=America/Sao_Paulo date -d "$(date +%Y-%m-01) -1 day" +%Y%m)   # competência (mês anterior)
   CA=$(TZ=America/Sao_Paulo date -d "$(date -d "$(date +%Y-%m-01) -1 day" +%Y-%m-01) -1 day" +%Y%m)   # anterior, para comparar
   ```

4. **Matriz segmento × canal**, para `$C` e `$CA`:

   ```sh
   for c in $C $CA; do echo "== $c"; Q $c <<'SQL'
   SELECT el.seg, el.canal, COUNT(*) AS elegiveis,
     COUNTIF(u.status = 'SUCESSO') AS sucesso,
     COUNTIF(u.status = 'FALHA') AS falha,
     COUNTIF(u.status = 'DADOS_INCOMPLETO') AS sem_contato,
     COUNTIF(u.status = 'AGUARDANDO_NOTIFICACAO') AS aguardando,
     COUNTIF(u.status IS NULL) AS sem_notificacao,
     COUNTIF(a.status IN ('ENTREGUE','RESPONDIDA')) AS wpp_entregue,
     COUNTIF(a.status IN ('PROCESSANDO','AGENDADA','SOLICITADA','ENVIADA') OR (a.id_message_broker IS NOT NULL AND a.status IS NULL)) AS wpp_transito,
     COUNTIF(a.status = 'ERRO') AS wpp_erro,
     COUNTIF(a.status = 'BLOQUEADA_OPTOUT') AS wpp_optout,
     COUNTIF(el.canal = 'WHATSAPP' AND u.external_id IS NOT NULL AND a.id_message_broker IS NULL) AS wpp_sem_ativo
   FROM el
   LEFT JOIN u ON u.grupo_guia_id = el.id AND u.tipo_notificacao = el.canal
   LEFT JOIN a ON el.canal = 'WHATSAPP' AND a.id_message_broker = u.external_id
   GROUP BY 1, 2 ORDER BY 2, 1
   SQL
   done
   ```

5. **Erros do WhatsApp por motivo e template** (`$C`):

   ```sh
   Q $C <<'SQL'
   SELECT el.seg, a.template, REGEXP_REPLACE(LEFT(a.erro, 120), r'\+?[0-9]{8,}', '[telefone]') AS erro, COUNT(*) AS n
   FROM el
   JOIN u ON u.grupo_guia_id = el.id AND u.tipo_notificacao = el.canal
   JOIN a ON a.id_message_broker = u.external_id
   WHERE el.canal = 'WHATSAPP' AND a.status = 'ERRO'
   GROUP BY 1, 2, 3 ORDER BY n DESC LIMIT 20
   SQL
   ```

6. **Resultado do agrupamento** (status dos grupos por segmento), para `$C` e `$CA`:

   ```sh
   for c in $C $CA; do echo "== $c"; Q $c <<'SQL'
   SELECT seg, status, COUNT(*) AS n FROM g GROUP BY 1, 2 ORDER BY 1, n DESC
   SQL
   done
   ```

7. Só se o usuário pedir `csv`: a lista dos casos a tratar (elegíveis sem notificação, sem contato ou com falha), **sem contato**, em `~/Downloads/agrupamento-bq-$C-problemas.csv`:

   ```sh
   Q $C csv > ~/Downloads/agrupamento-bq-$C-problemas.csv <<'SQL'
   SELECT el.id AS grupo_guia_id, el.cnpj, el.seg, el.plano, el.canal,
     COALESCE(u.status, 'SEM_NOTIFICACAO') AS status, u.motivo, a.status AS status_ativo
   FROM el
   LEFT JOIN u ON u.grupo_guia_id = el.id AND u.tipo_notificacao = el.canal
   LEFT JOIN a ON el.canal = 'WHATSAPP' AND a.id_message_broker = u.external_id
   WHERE u.status IS NULL OR u.status IN ('FALHA','DADOS_INCOMPLETO','AGUARDANDO_NOTIFICACAO') OR a.status = 'ERRO'
   ORDER BY el.canal, el.seg, status
   SQL
   ```

8. Apagar o temporário: `rm -rf "$D"`.

## Saída

Resumo curto, pronto para colar no chat do time:

1. Uma linha de veredito por segmento × canal: `entregue / elegíveis (%)`. No e-mail, entregue = `sucesso`; no WhatsApp, `wpp_entregue`. Ao lado, a variação em pontos percentuais contra a competência anterior.
2. O que ainda falta: `sem_notificacao` + `aguardando` (as crons dos dias 16 a 19 ainda pegam) e `wpp_transito` (o ativo envia no próximo horário comercial).
3. Falhas: `sem_contato`, `falha` e os 3 a 5 principais erros do WhatsApp. O "healthy ecosystem engagement" (131049), o "part of an experiment" (130472) e o opt-out de marketing (131050) são bloqueios da Meta para templates de categoria MARKETING. O "user is unreachable" (131026) é problema do número.
4. Agrupamento: quantos grupos em `SUCESSO_AGRUPAMENTO` x `AGRUPAMENTO_SEM_GUIA` x erros, contra a competência anterior. Destacar `SUCESSO_AGRUPAMENTO_SEM_ARQUIVO_GUIA_AVULSA` (as crons não pegam) e `GUIAS_AGUARDANDO_GERACAO` (nunca é reprocessado).
5. Rodapé: "Fonte: BigQuery, foto do fim do dia 15; segmento pelo snapshot de plano/regime (pode divergir ~1% do Postgres)".

Sem CNPJ, e-mail ou telefone no texto do chat. O CSV traz CNPJ: compartilhar só com quem trata os casos.

Prod é só leitura: a skill nunca dispara cron, rota ou reenvio. Se faltar envio, o relatório diz o que falta e quando roda a próxima cron. O disparo manual é decisão do usuário.
