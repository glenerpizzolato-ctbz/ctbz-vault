---
name: dead-letter-pubsub-experts-nfs
description: "Dead-letter do Pub/Sub no experts-nfs: o tópico experts-nfs.dead-letter não tem assinatura (descarta tudo), por que existe assim, o 409 do espelho de tickets NFEXP que manda ~1–4 mil mensagens/dia para lá e o que fazer antes de criar a assinatura"
metadata:
  type: project
tags:
  - experts-nfs
  - pubsub
  - dead-letter
---

# Dead-letter do Pub/Sub no experts-nfs (analisado em 2026-12-18)

## Estado em prd (`contabilizei-experts-prd`)

- Tópico `experts-nfs.dead-letter`: **0 assinaturas** e sem retenção no tópico. Mensagem que cai nele some na hora.
- Assinaturas com `dead_letter_policy` (5 tentativas) apontando para ele: `experts-nfs.sub.nfs-jira.update-issue`, `.cancelamento.nfs-concluida`, `.confianca.nfs-concluida` e `.ticket-jira.nfexp`.
- O agente do Pub/Sub (`service-754947058455@gcp-sa-pubsub`) tem `pubsub.publisher` e `pubsub.subscriber` no projeto, então o encaminhamento para a DLQ funciona, e é justamente isso que descarta as mensagens.
- Em dev o tópico também existe sem assinatura.

## Paradoxo: com DLQ sem assinatura, perde; sem DLQ, reprocessa

No incidente de 17/12 ([[experts-nfs-sem-banco-egress-2026-12-17]]), as assinaturas **sem** dead-letter (callback, notify WhatsApp, acknowledge v2) seguiram reentregando até a retenção e se recuperaram sozinhas. As **com** dead-letter desistiram depois de 5 tentativas (poucos minutos) e jogaram tudo fora: 201 do cancelamento, 19 da confiança (2 desfechos perdidos de fato) e os do ticket. Uma dead-letter sem assinatura é pior do que nenhuma.

## Por que nunca teve assinatura

Não achamos decisão de projeto (nem relação com emissão manual ou duplicidade). Histórico:

- 2025-04-07, PR #99 (Bitbucket), Gabriel Ganassin: "added dead lettering to update Jira sub", só o tópico e a política, sem consumidor.
- 2026-09-02, `5f524c9c`: o tópico de prd "já existia fora do terraform" e entrou como data source. O comentário de dev diz "nada consome esse tópico hoje".
- O código sabe da perda e se defende dela: os DTOs de confiança e de ticket aceitam qualquer corpo e descartam com 200, em vez de devolver 400 e mandar para a DLQ ("o desfecho evapora", `src/modules/v3/confianca/dto/index.ts`).
- Duplicidade não é risco: a emissão não passa por essas assinaturas (vai por Cloud Tasks), e os consumidores são idempotentes (fecha `SOLICITADO`, atualiza `PENDENTE`, `upsertSeMaisRecente`).

## Armadilha: o 409 do espelho NFEXP dead-letra quase tudo

- `EspelharTicketUsecase.execute` devolve 409 quando o card não tem nota e o evento tem menos de 2 min (`JANELA_VINCULO_NOTA_MS`), contando com a reentrega para depois dos 2 min responder 200 (`SEM_NOTA_FISCAL`).
- Na prática as 5 entregas acontecem em 61 a 85 s (medido em 18/12, 11h–13h UTC: 509 respostas 409 em 32 cards, nenhum log "evento ignorado"). O backoff de 10 s → 600 s é menor que o esperado. A 5ª entrega chega antes dos 2 min, e a mensagem vai para a DLQ.
- Resultado: `ticket-jira.nfexp` manda de 1.000 a 3.800 mensagens por dia para a DLQ (37.427 em 30 dias), quase todas de cards sem nota, que seriam descartadas de qualquer jeito. As outras assinaturas só mandaram no incidente (e 1 de cancelamento em 11/12).
- Por isso não dá para criar a assinatura e o alerta da DLQ sem antes resolver o 409: o alerta viveria disparando e a fila encheria de ruído.

## O que fazer

1. Corrigir o 409 do ticket: subir o `minimum_backoff` de `experts-nfs.sub.ticket-jira.nfexp` (ex: 30 s, como no cancelamento) e/ou as tentativas, para a janela de 2 min fechar antes da 5ª entrega.
2. Criar a assinatura pull `experts-nfs.dead-letter.sub` (retenção 7 dias, sem expiração), em dev e prd, pelo terraform.
3. Alerta de `num_undelivered_messages` > 0 nessa assinatura, no Cloud Monitoring.
4. Reprocessar com cuidado: os tópicos de origem são broadcasts de outros projetos (`notas-worker.bcast.nfs-concluida`, `ticketing.bcast.ticket-jira`). Republicar neles reentrega para todos os consumidores. O reprocesso deve chamar só a rota do experts-nfs, usando o atributo `CloudPubSubDeadLetterSourceSubscription` para saber a rota.

## Andamento (2026-12-18)

- Passo 1: [experts-nfs!358](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/merge_requests/358), `minimum_backoff` da `ticket-jira.nfexp` de 10 s para **60 s** (não 30 s: o Pub/Sub espaçou as entregas em ~12–26 s com mínimo de 10 s, então 30 s deixaria a 5ª entrega perto dos 2 min).
- Passos 2 e 3: [experts-nfs!359](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/merge_requests/359), assinatura pull `experts-nfs.dead-letter.sub` (dev e prd, 7 dias) e alerta `[NFS] Mensagem do Pub/Sub foi para a dead-letter`. O alerta conta o `dead_letter_message_count` por assinatura `experts-nfs.*` e manda para o canal `6388798739835665203` ("Engenharia Canais | Alertas"). Mergear depois do !358.
- Passo 4: decidido **não reprocessar** por enquanto. O alerta só informa a origem e como ler as mensagens sem consumir.
