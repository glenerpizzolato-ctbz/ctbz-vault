---
name: validar-saidas-de-rede-experts-nfs
description: "Rotas de leitura do experts-nfs para validar, depois de mudar egress/ingress, o PDF da invoice (html-to-pdf), a saída para serviços Google (back-worker) e para hosts públicos via Kong (Cloud NAT)"
metadata:
  type: reference
tags:
  - experts-nfs
  - testes
---

# Validar as saídas de rede do experts-nfs

Usado em 2026-12-17 (PRD-183364, experts-nfs!355, egress `ALL_TRAFFIC`). Chamar direto o Cloud Run de dev (`https://experts-nfs-416872398669.us-central1.run.app`) com `Authorization: Bearer $(gcloud auth print-identity-token)`. Todas só leem.

| O que prova | Rota | Esperado |
| --- | --- | --- |
| PDF pelo `function-html-to-pdf` | `GET /v1/download/invoice/cm1l2t8nw000313jkd88rn5tt` (invoice de teste da coleção Bruno) | 200 `application/pdf` (~10 s) |
| Saída para App Engine (back-worker) | `GET /v3/empresa/00000000000191/elegibilidade` (CNPJ fictício) | 404 `Empresa ... não encontrada` (o back-worker respondeu) |
| Saída para host público via Kong (Cloud NAT) | `GET /v3/emissor/lookup/address/80250104` (microservico-cep) | 200 com o endereço |

- As rotas `v3` não têm o prefixo `/v1`; só as de `internal` (ex: `/v1/download/invoice`).
- Em 2026-12-17 a `o11y-cloudrun-subnet` tinha Cloud NAT: com `ALL_TRAFFIC`, o CEP via `api-dev.contabilizei.com.br` respondeu 200.
- Armadilha de dev: `GET /v3/empresa/:cnpj/elegibilidade` de empresa real pode dar 500 `Cannot read properties of null (reading 'cidadeRegimeConfig')` quando a cidade não tem configuração de regime no banco de dev; não é rede.

## Armadilha: egress ALL_TRAFFIC derrubou o banco em prd (2026-12-17)

- Com `vpc_access.egress = ALL_TRAFFIC`, o boot da revisão falhou no `prisma.$connect()` com `Can't reach database server at /cloudsql/...` (conector do Cloud SQL embutido no Cloud Run). Em prd: 2.589 respostas 500 em ~17 min, até o rollback. Registro completo em PRD-183364 (comentário 30983117).
- O `DatabaseModule` (`src/configurations/database/index.ts`) registra `prisma = null` no container quando o `$connect()` do boot falha e não tenta de novo: toda rota com `prisma` injetado (DAOs, `CidadeRegimeConfigService`) quebra com `Cannot read properties of null (reading 'notaFiscal' | 'notaCancelada' | 'cidadeRegimeConfig')` até a instância ser trocada. Quem importa o `prisma` direto (ex: invoice) reconecta e segue funcionando.
- Dev falhou igual (rev. `00292-kwm`), mas passou despercebido: pouco tráfego, e as rotas de validação não usam o `prisma` injetado.
- **Validação depois de mexer em rede**: procurar `Can't reach database` e `Error connecting to database` nos logs do boot da revisão e chamar uma rota que use o `prisma` injetado (ex: `GET /v3/notas-fiscais/atendimento/origem/:id`), não só invoice, elegibilidade com CNPJ fictício e CEP.
- Rollback por `gcloud` (update-traffic, update --ingress) não funciona para o time: falta `artifactregistry.repositories.downloadArtifacts` no `contabilizei-tools-production`. O caminho é o retry do `service-account-prd` e do `deploy-prd` da última pipeline boa, e o revert do código depois: [[rollback-cloud-run-pelo-retry-do-deploy]].

### Como medir o estrago de uma janela de 500 (feito em 2026-12-17)

- `httpRequest.userAgent = APIs-Google` = push do Pub/Sub. As assinaturas que apontam para o experts-nfs ficam em `contabilizei-experts-prd`: `gcloud pubsub subscriptions list --format="value(name,pushConfig.pushEndpoint,deadLetterPolicy.deadLetterTopic)" | grep experts-nfs`.
- Três delas têm DLQ após 5 tentativas (`cancelamento.nfs-concluida`, `confianca.nfs-concluida`, `ticket-jira.nfexp`). **O tópico `experts-nfs.dead-letter` não tem assinatura**, então o que cai lá se perde. Para contar, usar a métrica `pubsub.googleapis.com/subscription/dead_letter_message_count`. As outras assinaturas reentregam até o fim da retenção (1 a 7 dias), e o backlog (`num_undelivered_messages`) mostra se elas se recuperaram.
- Para cruzar com o banco (`prd_experts_experts_nfs`): cancelamento perdido = `nota_cancelada.status = 'SOLICITADO'` parado. Confiança perdida = `avaliacao_confianca.desfecho = 'PENDENTE'` de nota cancelada (pelo `idNotaGerada` logado em "registrando desfecho de cancelamento"). Ticket perdido = `ticket_jira` desatualizado com nota vinculada (`jiraIssue`).
- Chamadas síncronas: `userAgent` e `referer` dizem quem chamou (`zendesk-agents`, `aida`, `atendimento-canais-admin`, app do Zendesk pela tela `/agent/tickets/…`). Nas escritas, o trace leva `cnpjEmissor` e `origem`; conferir em `nota_fiscal` e `lote_massivo` se houve nova tentativa depois.

Registro completo do incidente: [[experts-nfs-sem-banco-egress-2026-12-17]].
