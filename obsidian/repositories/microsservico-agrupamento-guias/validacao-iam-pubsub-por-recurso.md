---
name: validacao-iam-pubsub-por-recurso
description: "Evidência da validação em dev e prd depois de restringir o Pub/Sub da SA do microsservico-agrupamento-guias a cada tópico e subscription (vault-roleset !764/!765, 30/11/2026): IAM aplicado, troca de SA nos pods, regressão em dev, tráfego em prd, o que ficou sem cobertura e como revalidar"
metadata:
  type: project
tags:
  - microsservico-agrupamento-guias
  - seguranca
  - iam
  - pubsub
  - evidencia
validado_em: 2026-11-30
jira: PRD-180167 (e2e PRD-180169)
---

# Validação do IAM do Pub/Sub por recurso (30/11/2026)

Contexto: [[rota-pubsub-sem-autenticacao]] (Farol P0, seção 9). Os MRs vault-roleset !764 (dev, merge 15:24 UTC) e !765 (prd, merge 15:37 UTC) trocaram os papéis `pubsub.publisher`/`subscriber` no projeto inteiro por bindings em cada tópico e em cada subscription. O mapeamento do que o serviço usa está na mesma nota. O card do Jira será aberto depois; por enquanto a evidência fica aqui.

> [!IMPORTANT] O binding por recurso só foi aplicado por causa de uma ação manual do DevOps
> O DevOps aplicou manualmente permissão na SA do Vault para ela conseguir setar o IAM nos tópicos e subscriptions. Sem isso, o merge não aplica os bindings: ao adicionar um tópico ou subscription novo neste roleset (ou fazer o mesmo em outro serviço), pedir ao DevOps antes do merge. Ver [[vault-roleset-binding-por-recurso]].

**Resultado: nada quebrou nos dois ambientes.** Houve só uma janela de cerca de 2 minutos em prd, durante a troca do pod, em que o pod antigo perdeu a credencial (detalhe abaixo).

## 1. IAM aplicado (Cloud Asset, `gcloud asset search-all-iam-policies --query='policy:"<sa>"'`)

O merge recria o roleset, então a SA de runtime **muda de nome** (o epoch):

| Ambiente | SA antiga (apagada) | SA nova |
| --- | --- | --- |
| dev | `vaultmicrosservicoa-1784662999@contabilizei-dev-01` | `vaultmicrosservicoa-1796052857@contabilizei-dev-01` |
| prd | `vaultmicrosservicoa-1784663022@contabilizei-prod-01` | `vaultmicrosservicoa-1796053164@contabilizei-prod-01` |

Em dev ficaram no IAM 6 SAs intermediárias já apagadas (`deleted:serviceAccount:vaultmicrosservicoa-179605239x…`), de tentativas do roleset. Não têm efeito, só sujam a policy.

Para a SA nova, nos dois ambientes, o resultado foi idêntico e bate 1 a 1 com o mapeamento:

- Projeto `atendimento-canais-<env>`: só `cloudsql.client`, `cloudtrace.agent` e `logging.logWriter`. **Nenhum papel de Pub/Sub no projeto.**
- `roles/pubsub.subscriber` nas 9 subscriptions: `ms-agrupamento-guias.sub.{agrupar-guias, agrupar-guias-retry, processar-guia, processar-parcela, notifies-email, notifies-wpp, notificacao-diagnostico-bp, send-email-callback, send-wpp-callback}`.
- `roles/pubsub.publisher` nos 6 tópicos de `atendimento-canais-<env>`: `ms-agrupamento-guias.p2p.{agrupar-guias-retry, notificacao-diagnostico-bp, notifies-email, notifies-wpp}` e `email-service.p2p.{send-email, file-upload}`.
- O 7º tópico (`contabilizei-crm(-dev)/atendimento-zendesk.envio-whatsapp-ativo`) está no hcl, mas o dev não tem acesso ao Asset/IAM do projeto do CRM para ler. Em dev ele foi provado na prática (seção 3).
- Ainda existem com Pub/Sub no **projeto inteiro** 3 SAs de rolesets legados do agrupamento, sem pod: `-1775050887` (dev) e `-1775050936`/`-1775050998` (prd). Detalhe e arquivo de cada uma em "Pendências". As `vaultmicrosservicoa-1682…`, `-1756…` e `-1635…` **não são do agrupamento**: são do `microsservico-audit-guias`, cujo roleset tem o mesmo prefixo (a `-1756479811` é a SA ativa dele em `impostos-prd`, conferido no log do pod).

## 2. Troca de SA nos pods (Cloud Logging, container `microsservico-agrupamento-guias`)

| Ambiente | Pod antigo (SA antiga) | Primeiro `UNAUTHENTICATED` | Pod novo (SA nova) no ar |
| --- | --- | --- | --- |
| dev | `8584765886-*` | 15:34:44 UTC | `76f89764cf-hj8s7` às 15:35:35 (`Default credentials provider for service account vaultmicrosservicoa-1796052857…`) |
| prd | `686c87fbb9-jn6g8` | 15:39:51 UTC | `55c476949b-m5wq7` às 15:42:05 (`…vaultmicrosservicoa-1796053164…`) |

Os erros (`terminated streaming with exception` e `failed to send operations`, com `UNAUTHENTICATED: Request had invalid authentication credentials`) vieram **só dos pods antigos**: a chave da SA antiga foi invalidada quando o roleset apagou a SA, antes de o pod trocar. Em prd foram cerca de 2 min (15:39:51 a 15:42:05) com pull e ack falhando. O Pub/Sub reentrega o que não foi confirmado e o consumer confere se a mensagem já foi processada ("Consultando se a mensagem ja foi processada"), então não houve perda. Depois da troca **não apareceu nenhum `PERMISSION_DENIED` nem `UNAUTHENTICATED`** nos dois ambientes.

> [!WARNING] Toda mudança no hcl desse roleset recria a SA e derruba o pod antigo por alguns minutos
> O mesmo vale para os outros rolesets de kubernetes. Em mudanças futuras, avisar antes e, de preferência, aplicar fora dos dias 15 a 19 (crons de notificação) e fora do horário de pico do processamento de guias.

## 3. Dev: regressão completa (skill `regressao-notificacoes-agrupamento`)

Execução às 16:16 UTC, pod `76f89764cf-*` já com a SA nova, 22 grupos de massa sintética, todas as rotas (e-mail, WhatsApp e diagnóstico BP) e só o contato de teste (`checar` ok). Resultado do `verificar`: **45 OK e 1 FALHA**. A FALHA é o SN-11 no WhatsApp (`DADOS_INCOMPLETO`), armadilha conhecida desde 15/10 e sem relação com IAM (o WhatsApp exige e-mail, ver o playbook).

O que cada etapa prova, por recurso:

- **Publish em `notifies-email`, `notifies-wpp` e `notificacao-diagnostico-bp`, e consumo das subscriptions deles**: os controles foram criados para todos os grupos elegíveis. Log: `Publicado idControleNotificacao=… no tópico: projects/atendimento-canais-dev/topics/ms-agrupamento-guias.p2p.notificacao-diagnostico-bp`.
- **Publish em `email-service.p2p.file-upload` e `send-email`, e consumo de `send-email-callback`**: os 17 e-mails têm `external_id` do email-service e terminaram em `FALHA / ERRO_CALLBACK_ENVIO_EMAIL`, que é o esperado em dev (o SMTP de dev rejeita com 421). Ou seja, o callback voltou e foi consumido. O `templateId` e o `nomeGuia` bateram com o catálogo.
- **Publish em `contabilizei-crm-dev/atendimento-zendesk.envio-whatsapp-ativo`**: os 17 ativos (ids 2995 a 3011) chegaram em `mensagem_ativa` do atendimento-zendesk de dev às 16:16:36.
- **Consumo de `send-wpp-callback`**: 3 ativos foram a `ENVIADA > ENTREGUE` (SN-06, SN-14, BP-04) e o controle virou `SUCESSO`. Os outros ficaram em `SOLICITADA` pela fila do mesmo telefone de teste (armadilha conhecida do playbook).
- A massa foi apagada ao final (`limpar --aplicar`, 32 linhas).

Ajuste feito na skill: o `TPL` do `regressao.py` ainda tinha os UUIDs de template anteriores ao !103 (`8d278fab`/`c9085510`/`7c837342`) e acusava FALHA em todo e-mail. Passou para `4947c568` (SN), `cdd471af` (LP), `0efa5f10` (BP LP) e `e1ddf12d` (diagnóstico), os do `application-dev.yml`.

## 4. Prd: validação passiva (prd é só leitura, sem massa nem disparo)

Cloud Monitoring (`subscription/ack_message_count` e `num_undelivered_messages`), de 15:42:10 a ~16:12 UTC, com o pod novo:

| Subscription | Ack desde a troca | Backlog ~16:12 |
| --- | --- | --- |
| `processar-guia` | 27.389 | 20 |
| `processar-parcela` | 2.436 | 3 |
| `send-wpp-callback` | 55.662 | 0 |
| `send-email-callback` | 151 | 0 |
| `agrupar-guias`, `agrupar-guias-retry`, `notifies-email`, `notifies-wpp`, `notificacao-diagnostico-bp` | sem tráfego | 0 |

No log, o pod novo processa normalmente ("Processando message Cadastrar Guias/Parcelas", "Executando - Cadastrar Guias"). Os únicos `ERROR` são os de negócio que já existiam antes da troca (`CRIAR_PDF_AGRUPAMENTO` sem path, `uk_controle_guia_id_guia` duplicado, `ERRO_ANALISE_CONTROLE_GUIA`).

**Ainda sem prova funcional em prd**, por falta de tráfego no dia 30 (as crons rodam de 15 a 19): o consumo de `agrupar-guias`, `agrupar-guias-retry`, `notifies-*` e `notificacao-diagnostico-bp`, e o publish nos 7 tópicos (os 6 de `atendimento-canais-prd` e o ativo do CRM). Os bindings deles estão conferidos no IAM (seção 1, exceto o do CRM) e o mesmo código passou em dev.

## Como revalidar prd quando houver tráfego

- **No próximo ciclo (15/12, crons de e-mail a partir das 03:00 BRT)**: filtrar o log do container em `contabilizei-prod-01` por `PERMISSION_DENIED OR UNAUTHENTICATED` e conferir o relatório do dia 15 ([[relatorio-notificacoes-dia-15]]). Os controles devem sair de `AGUARDANDO_NOTIFICACAO`, os ativos devem chegar no atendimento-zendesk de prd e os e-mails devem ficar `SUCESSO`.
- Métricas: `ack_message_count` das 9 subscriptions e `send_message_operation_count` dos 6 tópicos em `atendimento-canais-prd` (script `metrics.sh` da sessão: API `monitoring.googleapis.com/v3/projects/<p>/timeSeries`, `crossSeriesReducer=REDUCE_SUM` agrupado por `subscription_id`/`topic_id`).
- Prova ativa antes do dia 15, se necessário: o grupo de teste de prd é o `671875` (contato do Glener, ver o playbook). Exige decisão do usuário, porque é disparo em prd.

## Pendências

Rolesets legados do agrupamento, de antes da mudança para o namespace `atendimento-canais` (o pipeline do vault-roleset só processa arquivo existente: renomear ou apagar o `.hcl` não apaga o roleset no Vault, então a SA continua viva com os papéis da última versão). Nenhum pod do agrupamento roda fora de `atendimento-canais-*` (log de 7 dias, conferido em 30/11/2026). Todos os papéis são no **projeto inteiro**:

| SA | Roleset (arquivo no vault-roleset) | Situação do arquivo | Papéis no GCP hoje |
| --- | --- | --- | --- |
| `vaultmicrosservicoa-1775050887@contabilizei-dev-01` (01/04/2026) | `contabilizei-private-cluster-dev-01/impostos-dev/microsservico-agrupamento-guias.hcl` | renomeado para `atendimento-canais-dev/` em `d1122f88` (03/06/2026); versão final em `git show d1122f88^:<caminho>`, linhas 1-11 (`contabilizei-impostos-teste`), 26-31 (`atendimento-canais-dev`) e 33-38 (`contabilizei-crm-dev`) | `atendimento-canais-dev`: pubsub.publisher, pubsub.subscriber · `contabilizei-crm-dev`: pubsub.publisher, pubsub.subscriber · `contabilizei-impostos-teste`: pubsub.publisher, pubsub.subscriber, cloudsql.client, cloudtrace.agent, logging.logWriter, storage.objectAdmin · `contabilizeiapp-dev-02`: storage.objectAdmin |
| `vaultmicrosservicoa-1775050936` e `-1775050998@contabilizei-prod-01` (01/04/2026, uma de cada roleset abaixo) | (a) `contabilizei-private-cluster-prod-01/impostos-prd/microsservico-agrupamento-guias.hcl` (**ainda existe**, linhas 1-10, 25-30 e 32-37) e (b) `contabilizei-private-cluster-prod-01/impostos/microsservico-agrupamento-guias.hcl` (renomeado para `atendimento-canais-prd/` em `952a6180`, 08/06/2026, mesmas linhas em `git show 952a6180^:<caminho>`) | (a) ativo no repo; (b) órfão no Vault | as duas: `atendimento-canais-prd`: pubsub.publisher, pubsub.subscriber · `contabilizei-crm`: pubsub.publisher, pubsub.subscriber · `contabilizei-impostos`: pubsub.publisher, pubsub.subscriber, cloudsql.client, cloudtrace.agent, logging.logWriter, storage.objectAdmin · `contabilizeiapp`: storage.objectAdmin |

O dev não consegue saber qual das duas SAs de prd é de qual roleset (as duas nasceram com 1 min de diferença no apply do `fdc81bdf`). O DevOps tira a dúvida com `vault read gcp-roleset-kubernetes/roleset/<nome>` (campo `service_account_email`). Os `secretmanager.secretAccessor` em `contabilizei-sm-*` (secrets `db_password`, `sso_key`, `AUTH_TOKEN_CRM`, `HEIMDALL_*`) ficam no nível do secret e não aparecem no IAM do projeto.

O que pedir:
- Apagar no Vault os rolesets órfãos (b) de prd e o `impostos-dev` de dev, o que apaga as SAs e os bindings.
- Apagar o arquivo (a) `impostos-prd/microsservico-agrupamento-guias.hcl` e o roleset dele. Antes, migrar o configmap de prd (`k8s-configmap/.../atendimento-canais-prd/microsservico-agrupamento-guias.yaml`), que ainda lê os secrets `microsservicoagrupamentoguiasimpostospdp_*` desse roleset.
- Fora do agrupamento: o `microsservico-audit-guias` também tem `pubsub.publisher`/`subscriber` no projeto `contabilizei-impostos(-teste)` inteiro (`-1682…`, `-1756…`), mas esse é outro serviço, com outro dono.
- Card: PRD-180167 (sub-tasks PRD-180168 de desenvolvimento e PRD-180169 de e2e, com esta evidência nos comentários, em 30/11/2026).
