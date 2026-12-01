---
name: pubsub-node-timeout-por-publish
description: "No @google-cloud/pubsub (Node), setPublishOptions muda o Topic em cache para todos os publishes seguintes; para um timeout por publish, criar um Topic próprio com pubsub.topic(path, { gaxOpts: { timeout } })"
metadata:
  type: reference
tags:
  - bibliotecas
  - pubsub
  - nodejs
---

# Timeout por publish no @google-cloud/pubsub (Node)

**Armadilha**: `topic.setPublishOptions({ gaxOpts: { timeout } })` altera o próprio objeto `Topic`. Se o `Topic` é reaproveitado (cache por instância, como se recomenda para não recriar o publisher em lote a cada publish), o timeout:

- fica valendo para os publishes seguintes que não passam timeout nenhum;
- é sobrescrito por outra requisição tratada ao mesmo tempo na instância (Cloud Run com `containerConcurrency` > 1), que pode cortar o publish da outra ou deixá-lo passar do prazo dela.

**Como fazer**: deixar o `Topic` em cache sem opções e, quando o publish precisa de prazo próprio (ex: o que resta da tentativa antes do timeout do Cloud Run), criar um `Topic` só para ele: `pubsub.topic(path, { gaxOpts: { timeout: timeoutMs } })`. Esse `Topic` usa o mesmo cliente; o custo é um publisher em lote a mais por publish. O `gaxOpts.timeout` limita o publish inteiro, incluindo os retries automáticos do cliente (até 60 s por padrão).

Visto no review do experts-functions!16 (2026-12-01, `functions/email-holerites/src/services/email-service.publisher.ts`). Contexto: [[observabilidade-holerite]].
