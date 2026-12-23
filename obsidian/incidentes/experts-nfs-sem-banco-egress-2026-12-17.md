---
name: experts-nfs-sem-banco-egress-2026-12-17
description: "experts-nfs sem banco em prd em 17/12/2026 (14:39–14:56 BRT) após egress ALL_TRAFFIC da PRD-183049: timeline, causa (conector Cloud SQL + prisma nulo sem retry), impacto por rota e chamador, reprocessados × perdidos, situação e ações"
metadata:
  type: project
tags:
  - incidentes
  - experts-nfs
  - PRD-183049
data: 2026-12-17
fonte_local: "~/Downloads/incidents/2026-12-17-experts-nfs-sem-banco-egress-all-traffic.md"
---

> Cópia do registro local do incidente. Os comentários de incidente do PRD-183364 (30983117 e 30983609) foram extraídos para cá, para serem removidos do Jira. Relacionadas: [[validar-saidas-de-rede]] (experts-nfs), [[abertura-automatica-ip-grafana]], [[auditoria]] (atendimento-canais-admin), [[2026-12-17-ingress-internal-experts-functions]] (performance).

# Incidente 2026-12-17: experts-nfs sem acesso ao banco após egress ALL_TRAFFIC

| Campo | Valor |
| --- | --- |
| **Data** | 2026-12-17 (quinta-feira) |
| **Duração** | ~17 min com o experts-nfs sem banco (14:39:13 → 14:56:48 BRT) + ~5 min com o download de invoice quebrado (14:56 → 15:01 BRT) |
| **Serviços afetados** | `experts-nfs` (prd), `function-html-to-pdf` (prd, efeito do rollback) |
| **Severidade** | 3 - Médio (IP-4632): emissão, cancelamento e consulta de NFS-e falharam para agentes, AIDA, Copilot e admin |
| **Status** | Mitigado (rollback). Causa raiz da falha de conexão ainda em investigação |
| **Origem** | Deploy da [PRD-183049](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183049) (Segurança P1: restringir ingress das experts-functions), sub-task [PRD-183364](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183364) |
| **Detecção** | Validação pós-deploy (manual), ~11 min depois do início |
| **Registro no Jira** | [IP-4632](https://contabilizeicontabilidade.atlassian.net/browse/IP-4632) (incidente, resolvido em 2026-12-17) e plano de ação [IP-4633](https://contabilizeicontabilidade.atlassian.net/browse/IP-4633) (criado à mão: em Médio a automação não gera) |

Horários em BRT (UTC−3). Entre parênteses, UTC quando ajuda a cruzar com logs.

## Resumo

Para fechar o ingress `internal` do `function-html-to-pdf` (PRD-183049), o experts-nfs precisava chamar o html-to-pdf saindo pela VPC. O [experts-nfs!355](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/merge_requests/355) trocou o egress do Cloud Run de `PRIVATE_RANGES_ONLY` para `ALL_TRAFFIC`, e o [experts-functions!19](https://gitlab.com/ctbz/experts/backend/experts-functions/-/merge_requests/19) passou o html-to-pdf para `internal`.

Com `ALL_TRAFFIC`, a revisão nova do experts-nfs não conseguiu conectar no Cloud SQL ao subir. O código não tenta de novo: deixa o cliente do banco nulo para as rotas que o recebem por injeção. Durante ~17 min, essas rotas responderam 500: emissão, cancelamento, elegibilidade, espelho de ticket e desfechos.

O rollback dos dois MRs normalizou o serviço. O impacto residual é este: 6 emissões do Copilot a confirmar, 1 lote massivo a refazer, 1 cancelamento do AIDA a conferir e 2 desfechos de confiança perdidos.

## Linha do tempo

| BRT | UTC | Evento |
| --- | --- | --- |
| 14:11 | 17:11 | Merge do experts-nfs!355 (egress `ALL_TRAFFIC`) |
| 14:18 | 17:18 | Merge do experts-functions!19 (html-to-pdf `internal`) |
| 14:24–14:26 | 17:24–17:26 | Deploy em dev do mesmo egress. O boot já tem `Can't reach database server` e às 14:29 aparece um 500 de `cidadeRegimeConfig`. **Não percebido**: foi lido como dado faltando no banco de dev |
| 14:39:13 | 17:39:13 | Revisão `experts-nfs-00233-mqm` (egress all-traffic) assume 100% do tráfego em prd. No boot, `prisma.$connect()` falha (`Can't reach database server at /cloudsql/contabilizei-experts-prd:us-central1:contabilizei-experts:5432`). **Início do impacto** |
| 14:43 | 17:43 | html-to-pdf `internal` em prd (revisão `00012-9ls`) |
| 14:50 | 17:50 | **Detecção** na validação pós-deploy: salto de 500 no experts-nfs (antes, ~13 por **dia**) |
| 14:53 | 17:53 | Decisão de rollback. A tentativa por `gcloud` é recusada por falta de permissão (`artifactregistry.repositories.downloadArtifacts` em `contabilizei-tools-production`), e o rollback segue pela pipeline |
| 14:56:27 | 17:56:27 | Revisão `experts-nfs-00234-9h7` (egress private-ranges-only) assume o tráfego. **Fim dos erros de banco**: 0 respostas 500 desde então |
| 14:59–15:00 | 17:59–18:00 | Efeito esperado da ordem do rollback: o experts-nfs volta a sair pela internet e o html-to-pdf `internal` recusa a chamada. São 6 downloads de invoice com 404 |
| 15:01:38 | 18:01:38 | Revisão `function-html-to-pdf-00013-l9v` com ingress `all`. **Fim do impacto**. O html-to-pdf volta a responder 200 (96 de 96 nos minutos seguintes) |
| 15:05–15:40 | | Levantamento do impacto: logs, Pub/Sub (DLQ e backlog), banco de prd (leitura), Firestore do Copilot e logs do admin |

## Causa

### Gatilho

O egress `ALL_TRAFFIC` no Cloud Run do experts-nfs ([experts-nfs!355](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/merge_requests/355), parte da [PRD-183049](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183049)) faz a conexão com o Cloud SQL passar pela VPC compartilhada, pelo socket `/cloudsql/...` do conector embutido. Ao subir, a primeira conexão falhou: os 15 `Can't reach database server` estão todos no minuto 14:39.

**Ainda em aberto**: por que o conector do Cloud SQL não conecta nos primeiros segundos com `ALL_TRAFFIC`. Dev falhou do mesmo jeito, então a diferença entre as instâncias não explica. Prd tem IP privado `10.20.16.3` na `vpc-experts-prd-v2`, e dev só tem IP público. Precisa olhar com o DevOps o firewall de saída e o Cloud NAT da VPC compartilhada.

### Agravante (código)

Em `src/configurations/database/index.ts` (`DatabaseModule`), quando o `$connect()` do boot falha, o app registra `prisma = null` no container (awilix) e **não tenta de novo**. Uma falha de segundos na subida vira erro permanente em toda rota que recebe o `prisma` por injeção (DAOs, `CidadeRegimeConfigService`), até a instância ser trocada. O resultado foram 2.940 erros `Cannot read properties of null (reading 'notaCancelada' | 'cidadeRegimeConfig' | 'notaFiscal' | 'loteMassivo')`. As rotas que importam o `prisma` direto reconectaram e seguiram funcionando: download de invoice e parte das consultas.

### Por que passou em dev

Dev falhou igual, mas não percebemos:

- Dev tem pouquíssimo tráfego: foram 6 requisições na revisão.
- As rotas usadas na validação não dependem do `prisma` injetado: invoice, elegibilidade com CNPJ fictício e CEP.
- O 500 de `cidadeRegimeConfig` foi interpretado como dado de dev.

## Impacto

Na janela da revisão `00233-mqm` (14:39:13 → 14:56:48) foram **29.812 requisições**, das quais **2.589 tiveram resposta 500 (8,7%)**: 1.565 de eventos assíncronos (push do Pub/Sub) e 1.024 de chamadas síncronas.

### Assíncronos (push do Pub/Sub)

| Evento (rota) | Assinatura | 500 | Política | Resultado |
| --- | --- | --- | --- | --- |
| Desfecho de cancelamento (`POST /v3/emissor/cancelamento/desfecho`) | `experts-nfs.sub.cancelamento.nfs-concluida` | 1.148 | DLQ após 5 tentativas | 201 mensagens na DLQ. ✅ **Nada perdido**: nenhum pedido `SOLICITADO` ficou em aberto |
| Motor de confiança (`POST /v3/confianca/desfecho`) | `experts-nfs.sub.confianca.nfs-concluida` | 105 | DLQ após 5 tentativas | 19 mensagens na DLQ. ❌ **2 desfechos perdidos** (abaixo); as outras 20 notas não tinham nada a registrar |
| Espelho de ticket do Jira (`POST /v3/ticket/jira`) | `experts-nfs.sub.ticket-jira.nfexp` | 210 | DLQ após 5 tentativas | 13 tickets. ✅ **Nada perdido**: 11 não têm nota vinculada, NFEXP-426486 foi corrigido pelo evento seguinte e NFEXP-426975 já estava certo |
| Callback da emissão (`POST /v3/emissor/callback`) | `experts-nfs.sub.v3.emissor-callback.result` | 28 | sem DLQ, reentrega até 1 dia | ✅ Reprocessado (backlog 0) |
| Notify WhatsApp (`POST /v3/emissor/notify/whatsapp`) | `experts-nfs.sub.v3.emissor-callback.whatsapp-message` | 26 | sem DLQ, reentrega até 1 dia | ✅ Reprocessado (backlog 0) |
| Acknowledge v2 (`POST /v2/emissor/acknowledge`) | `experts-nfs.sub.nfs-concluida` | 14 | sem DLQ, reentrega até 7 dias | ✅ Reprocessado |

### Síncronos de leitura (sem perda de dado; o usuário viu erro na hora)

| Rota | Chamadas com 500 | Quem chamou |
| --- | --- | --- |
| `GET /v3/empresa/:cnpj/elegibilidade` | 813 | App do Zendesk na tela do ticket (660, em 560 tickets e 511 empresas), clientes `axios` (109), AIDA (17), admin (16), outras telas do Zendesk (11) |
| `GET /v3/notas-fiscais/atendimento/origem/:id` | 175 | `zendesk-agents` (Copilot) |
| `GET /v3/lotes-massivos/:cnpj` | 24 | atendimento-canais-admin |
| `POST /v3/emissor/atividades/resumo-impostos` | 21 | App do Zendesk (10 tickets). É cálculo, sem gravação |
| `POST /v1/notas-recorrentes/:cnpj` | 1 | atendimento-canais-admin. É a **listagem** de recorrências: usa POST para mandar o filtro e não grava nada |

### Síncronos de escrita

| Chamada | Falhas | Quem |
| --- | --- | --- |
| `POST /v3/emissor/emitir` | 20 chamadas, 16 tickets | Copilot/`zendesk-agents` (11 chamadas, 7 tickets), AIDA (6 chamadas, 6 tickets) e IA do WhatsApp `WHATSAPP_IA_V3` (3 chamadas, 3 tickets, sem user-agent; achada depois, no cruzamento por `origemId`) |
| `POST /v3/emissor/cancelar-nota` | 3 chamadas, 1 nota | AIDA |
| `POST /v3/lotes-massivos` | 4 chamadas, 1 empresa | atendimento-canais-admin |
| `GET /v1/download/invoice/:id` | 6 (404) | Download do PDF da invoice, entre 14:59 e 15:00, pela ordem do rollback |

### Fora do impacto

O holerite, o email-sender e o experts-clientes-emails (experts-functions!18, ingress `internal`) seguiram funcionando durante e depois do incidente.

## Situação de cada item afetado

### Eventos assíncronos

- ✅ Callback, notify WhatsApp e acknowledge: reprocessados. Desfecho de cancelamento e espelho de ticket: sem perda.
- ✅ **2 avaliações de confiança** que ficaram `PENDENTE` (notas `01MA2C51484ZX6GYGW46NBAEMP` e `01MA2BRVXPNHGM23NHDQG1ATDW`, COPILOT_ACTIONS): **corrigidas em 2026-12-17** com o UPDATE abaixo, aprovado e executado numa transação. Foram 2 linhas, e as duas estão agora `CANCELADA` com `desfecho_origem = BCAST_NFS_CONCLUIDA`.
  ```sql
  BEGIN;
  UPDATE avaliacao_confianca SET desfecho = 'CANCELADA', desfecho_at = '2026-12-17 17:55:12.173', desfecho_origem = 'BCAST_NFS_CONCLUIDA'
   WHERE id_nota_fiscal = '01MA2C51484ZX6GYGW46NBAEMP' AND desfecho = 'PENDENTE';
  UPDATE avaliacao_confianca SET desfecho = 'CANCELADA', desfecho_at = '2026-12-17 17:48:51.142', desfecho_origem = 'BCAST_NFS_CONCLUIDA'
   WHERE id_nota_fiscal = '01MA2BRVXPNHGM23NHDQG1ATDW' AND desfecho = 'PENDENTE';
  -- conferir: 2 linhas CANCELADA; senão ROLLBACK
  COMMIT;
  ```
  Serviço `prd_experts_experts_nfs_rw`. São 2 linhas em `avaliacao_confianca`, 1 por UPDATE.

### Atendimentos (escritas que falharam)


Fonte: logs do experts-nfs (`origemId` de cada emissão), cruzados com a tabela `nota_fiscal` e com a listagem de notas da plataforma (`GET /v3/notas-fiscais/plataforma/:cnpj`). A listagem mostra também o que foi emitido direto na plataforma, e quem emitiu sai do log de alterações de cada nota. Os números de ticket são do Zendesk. Horários em BRT.

**Resumo**: 16 tickets tiveram emissão com erro (20 chamadas), mais 1 cancelamento do AIDA e 1 lote massivo do admin.

* ✅ 13 emitidos ou sem perda. Em 7 deles, a nota foi emitida direto na plataforma: 6 pelo agente e 1 pelo próprio cliente.
* ➖ 1 refeito pelo agente, mas recusado pela prefeitura por outro motivo.
* ❌ 2 sem nota depois do incidente: #30757236 (AIDA) e #30740741 (Copilot).
* ❓ O lote massivo, que alguém precisa criar de novo.

**AIDA (6 tickets, emissão)**. Segundo o time do AIDA, 5 foram transferidos para emissão manual e 1 seguiu em atendimento.

| Ticket | Falhou | O que aconteceu depois | Situação |
| --- | --- | --- | --- |
| #30760270 | 14:50 | Agente emitiu pelo Copilot às 15:53 (nº 2) | ✅ Emitida |
| #30760324 | 14:44 | Agente emitiu pelo Copilot às 15:53 (nº 3) | ✅ Emitida |
| #30759304 | 14:46 | O ticket já tinha 2 notas emitidas pela IA às 14:20 e 14:26 (nº 16 e 17). A tentativa com erro era uma 3ª | ✅ Sem perda |
| #30757236 | 14:40 | Nenhuma nota emitida depois. A última nota da empresa é de 16/12 (nº 26) | ❌ Sem nota: transferido para manual, mas a nota não foi emitida |
| #30759821 | 14:43 | O próprio cliente emitiu na plataforma às 14:54 (nº 4) | ✅ Emitida |
| #30759339 | 14:50 | O agente emitiu na plataforma às 15:28 (nº 5) | ✅ Emitida |

**IA do WhatsApp** (`WHATSAPP_IA_V3`, 3 tickets, emissão). Estes não apareciam na contagem anterior.

| Ticket | Falhou | O que aconteceu depois | Situação |
| --- | --- | --- | --- |
| #30760369 | 14:47 | A nota já tinha sido emitida às 14:39 (nº 27), ainda na revisão anterior. A chamada com erro era uma repetição | ✅ Sem perda |
| #30760516 | 14:42 | Agente emitiu pelo Copilot às 15:11 (nº 29) | ✅ Emitida |
| #30760718 | 14:56 | Agente tentou pelo Copilot às 15:04, e a prefeitura recusou: código do município do tomador inválido, sem relação com o incidente | ➖ Pendente por outro motivo |

**Copilot (7 tickets, 11 chamadas, emissão)**

| Ticket | Falhou | O que aconteceu depois | Situação |
| --- | --- | --- | --- |
| #30759086 | 14:46 e 14:47 | Reemitida às 15:26 (nº 6), cancelada às 15:31 e emitida de novo às 15:36 (nº 7). Foi uma correção, não duplicidade | ✅ Emitida |
| #30760325 | 14:50 | O agente emitiu 2 notas na plataforma às 14:50 e às 14:51 (nº 68 e 69) | ✅ Emitidas |
| #30760327 | 14:53 | O agente emitiu na plataforma por volta das 14:53 (nº 35) e recusou a sugestão do Copilot às 14:55 | ✅ Emitida |
| #30760553 | 14:54 (2×) | O agente emitiu na plataforma às 14:55 (nº 6) | ✅ Emitida |
| #30760260 | 14:54 e 14:56 | O agente emitiu as 2 notas na plataforma às 14:55 e às 14:56 (nº 2 e 3) | ✅ Emitidas |
| #30760088 | 14:40 e 14:41 | O agente emitiu 3 notas na plataforma entre 14:41 e 14:43 (nº 32 a 34) | ✅ Emitidas |
| #30740741 | 14:42 | Nenhuma nota emitida depois. A última nota da empresa é de 07/12 (nº 63) e está cancelada | ❌ Sem nota |

**Cancelamento (AIDA, 1 nota)**: ✅ a nota **foi cancelada**.

* A 1ª tentativa (14:42) cancelou na plataforma e só falhou ao gravar no experts-nfs.
* As tentativas 2 e 3 receberam da plataforma "nota já cancelada".
* Falta só o registro do cancelamento no histórico do experts-nfs.
* ⚠️ A IA recebeu erro nas 3 tentativas, então o cliente pode ter ouvido que o cancelamento não deu certo.

**Lote massivo (admin, 1 empresa)**: ❓ as 4 tentativas falharam antes de gravar, então não há lote nem risco de duplicidade. Quem opera precisa clicar em "Novo lote" de novo, e não dá para saber quem foi, porque a emissão massiva não grava auditoria.

A lista com CNPJ de cada escrita que falhou está, só local, em `~/Downloads/tests/prd-183364/incidente-escritas-falhas.tsv`. Ela não vai para o Jira.

## Achados à parte

- **A DLQ do experts-nfs descarta tudo**: o tópico `experts-nfs.dead-letter` (contabilizei-experts-prd) não tem nenhuma assinatura. Toda mensagem que vai para lá se perde. Isso vale sempre, não só no incidente: o `ticket-jira.nfexp` manda de 10 a 20 mensagens a cada 10 min no dia a dia.
- **A emissão massiva do admin fica fora da auditoria**: `/api/emissao/lotes-massivos` não chama `registrarAuditoria`, e o log do Cloud Run do admin não tem o e-mail do usuário.
- **Rollback por `gcloud` não é opção para o time**: falta `artifactregistry.repositories.downloadArtifacts` no `contabilizei-tools-production`. O caminho foi o retry do deploy da pipeline anterior nos dois serviços (no experts-nfs, ~2 min do primeiro clique até a revisão boa assumir), e os reverts de código vieram depois: [[rollback-cloud-run-pelo-retry-do-deploy]]. (Corrigido em 2026-12-23: a nota dizia "revert + pipeline".)

## Lições

- A validação pós-deploy de uma mudança de rede precisa procurar `Can't reach database` e `Error connecting to database` logo depois do boot da revisão. Também precisa exercitar uma rota que use o `prisma` injetado, não só rotas de leitura que importam o `prisma` direto.
- Um 500 inesperado logo depois de um deploy de rede é suspeito até prova em contrário. Em dev, o 500 de `cidadeRegimeConfig` às 14:29 foi lido como "dado faltando no banco de dev" e registrado assim na validação (PRD-183364, comentário de 14:36). Era o mesmo sintoma do incidente.
- Validar em dev com poucas requisições não prova que a revisão está saudável. Dev teve 6 requisições na revisão nova.
- A ordem do rollback importa: voltar o experts-nfs antes do html-to-pdf causou ~5 min de download de invoice quebrado (404). Como o banco era o impacto maior, a ordem estava certa, mas os dois reverts deveriam ter subido juntos.
- Rollback por `gcloud` não estava disponível para o time (sem permissão no Artifact Registry). O que funcionou foi o retry do deploy anterior: [[rollback-cloud-run-pelo-retry-do-deploy]].

## Ações

| # | Ação | Onde | Prioridade | Status |
| --- | --- | --- | --- | --- |
| 1 | Criar uma assinatura com retenção de 7 dias no `experts-nfs.dead-letter`, um alerta de mensagens na DLQ e investigar o dead-letter contínuo do `ticket-jira.nfexp` | Terraform do experts-nfs | Alta | Analisado em 2026-12-18: [[dead-letter-pubsub]] (o 409 do ticket precisa ser corrigido antes) |
| 2 | **Abertura automática de incidente** (como no padrão Grafana → JSM Ops que abre IP, ver `incidentes/abertura-automatica-ip-grafana.md` no vault): alerta de taxa de 5xx do experts-nfs (ex: > 2% em 5 min, ou > N 500 por minuto, contra ~13 por dia normalmente) que abre o incidente e avisa o canal do time, principalmente logo após um deploy | Grafana (pasta Experts, contact point `ATENDIMENTO CANAIS - V2`) | Alta | ✅ Regra criada em 2026-12-18 com `og_priority: P3` (validação, ainda não abre IP) |
| 3 | **Falhar rápido sem banco**: o `DatabaseModule` deve tentar de novo o `$connect()` e, se não conseguir, derrubar o boot ou não ficar pronto (probe), em vez de registrar `prisma = null`. Assim o Cloud Run não troca o tráfego para uma revisão quebrada | experts-nfs, `src/configurations/database/index.ts` | Alta | A fazer |
| 4 | Descobrir por que o Cloud SQL não conecta com egress `ALL_TRAFFIC` (firewall de saída e Cloud NAT da VPC compartilhada, conector do Cloud SQL) antes de qualquer nova tentativa no html-to-pdf `internal` | DevOps + experts-nfs | Alta | Em aberto, bloqueia o PRD-183364 |
| 5 | Checklist de validação depois de mudança de rede: procurar `Can't reach database` e `Error connecting to database` no boot da revisão, exercitar uma rota que use o `prisma` injetado (ex: `GET /v3/notas-fiscais/atendimento/origem/:id`) e comparar a taxa de 5xx com a janela anterior | Vault (`repositories/experts-nfs/validar-saidas-de-rede.md`) | Média | Feito no vault |
| 6 | Corrigir as 2 avaliações de confiança (UPDATE acima) | Banco do experts-nfs, prd | Média | ✅ Feito em 2026-12-17 (UPDATE 1 + 1, conferido) |
| 7 | Fechar os pendentes do Copilot (6 tickets), o cancelamento do AIDA e o lote massivo | Atendimento, AIDA, admin | Média | A comunicar |
| 8 | Registrar a criação de lote massivo (sucesso e falha) na auditoria do admin, com o e-mail do JWT | atendimento-canais-admin | Baixa | A fazer |
| 9 | Corrigir o PRD-183364: "2 cancelamentos do AIDA" → 1 nota; "recorrência perdida" → era leitura | Jira | Baixa | A fazer |

## Revisão dos alertas (feita em 2026-12-18)

**Nenhum alerta do experts-nfs disparou no incidente.** Os dois alertas do espaço "Engenharia Canais | Alertas" daquele dia não tinham relação com os 5xx:

- 13:19 BRT, `All Cloud Run - Container Memory Utilization` do `experts-async-publisher` (0,812 > 0,8): antes do incidente e de outro serviço.
- 14:53 BRT, `functions de holerite: log ERROR` no `function-html-to-pdf`: casou com o log de auditoria ERROR da tentativa de rollback por `gcloud run services update` sem permissão. Efeito colateral do rollback, não do incidente. A política é log match com `autoClose` de 24h e ficou aberta.

Por que nenhum alerta pegou os 5xx (taxa de 4 a 14% por minuto, ~150 5xx/min, de 14:40 a 14:57 BRT):

| Alerta | Por que não disparou |
| --- | --- |
| Cloud Monitoring `Burn rate on 90% - Disponibilidade` (SLO de 90% por dia, burn rate > 10 em 1h) | Matematicamente impossível: com SLO de 90%, burn rate 10 exige 100% de erro. No incidente o burn rate máximo foi ~1,4 |
| Grafana `HTTP Error % • CANAIS • OPSGENIE` e `• CHAT` (limiar > 10%, `for: 5m`, OTel no Mimir) | A taxa oscilou em volta de 10%. Só ficou `Pending` às 14:54:20 BRT e voltou a `Normal` às 14:57:20 com o rollback, sem completar os 5 min. Às 14:46 e 14:50 a query deu erro (`Normal (Error)`) e o `execErrState: OK` engoliu. Mesmo disparando, vai para o contact point antigo `ATENDIMENTO CANAIS`, que não abre IP ([[abertura-automatica-ip-grafana]]) |
| `[ANY ERROR] [NFS] experts-nfs errors` e `experts_nfs - ERRORS COUNT` | Desativados |

Backtest de 30 dias (18/11 a 18/12/2026, `run.googleapis.com/request_count` do Cloud Run, janelas de 5 min): o recorde fora do incidente foi 140 5xx em 5 min (0,7%). Com **> 2% de 5xx e ≥ 20 5xx em 5 min**, as únicas janelas que passam são as do incidente (zero falso positivo); com > 1% entram 2 janelas a mais (24/11 21:25 e 10/12 23:15 UTC). A regra proposta (> 2%, ≥ 30, avaliada a cada 1 min, `for: 2m`) ficaria `Firing` por volta de 14:44 BRT, ~5 min depois do início e ~6 min antes da detecção manual (14:50).

### Regra criada (2026-12-18)

- Grafana, pasta Experts, grupo `experts-nfs IP automático` (a cada 1 min), uid `bg7nusfuyae4ga`: `experts-nfs - Taxa de 5xx > 2% em 5 min (mín. 30 5xx) • IP`.
- Datasource `GCP (Stackdriver)` em PromQL, projeto `contabilizei-experts-prd`: `(5xx/total*100) and on() (5xx >= 30)` sobre `run_googleapis_com:request_count` do `experts-nfs` em `[5m]`; limiar > 2, `for: 2m`, `noData: OK`, `execErrState: Error`.
- Contact point `ATENDIMENTO CANAIS - V2` (JSM Ops), labels `team: canais`, `service: experts-nfs`, `og_priority: P3`. Com P3 o alerta só fica registrado no JSM Ops; para abrir IP, trocar o label para `P1` ou `P2` depois da validação.
- Testada contra o incidente pelo `/api/ds/query`: passa de 2% às 17:41 UTC e ficaria `Firing` por volta de 17:43–17:44 UTC (14:43–14:44 BRT).
- Cópia `• CHAT` (uid `fg7nv3mibk6bkc`, mesmo grupo e mesma condição) no contact point `EXPERTS` (Google Chat, o mesmo das regras `• CHAT` da Ultimate), sem `og_priority`. Ao mudar a condição, mudar nas duas.
- Criada pela API do ruler (`POST /api/ruler/grafana/api/v1/rules/<folderUID>`), editável pela tela. A API de provisionamento (`/api/v1/provisioning/alert-rules`) dá 403 para a conta (falta `alert.provisioning.provenance:write`).

## Estado da PRD-183049 depois do incidente

- **PRD-183049 virou entrega parcial**: título, descrição e critérios ajustados para o experts-functions!18. Holerite, email-sender e clientes-emails com ingress `internal` seguem em prd e funcionando. A evidência ficou na PRD-183213 (comentário 30978814); PRD-183212 concluída.
- **experts-nfs!355 e experts-functions!19**: revertidos nas revisões e no código, pelo [experts-nfs!356](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/merge_requests/356) e pelo [experts-functions!20](https://gitlab.com/ctbz/experts/backend/experts-functions/-/merge_requests/20). Sem esses merges, o próximo deploy reaplicaria a mudança.
- **O restante foi para a [PRD-183550](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183550)** (To-do, pendente de análise com SecOps): html-to-pdf, `pendencias-oportunidades` e `zendesk-organizations-update`. A PRD-183364 foi movida para ela, e as evidências da tentativa estão no comentário 30985727.

## Evidências e fontes

- Jira: [PRD-183049](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183049), [PRD-183364](https://contabilizeicontabilidade.atlassian.net/browse/PRD-183364) (comentários 30981293 com a validação em dev, 30983117 com o incidente e 30983609 com reprocessados × perdidos) e PRD-183213 (testes).
- MRs: [experts-nfs!355](https://gitlab.com/ctbz/experts/backend/experts-nfs/-/merge_requests/355), [experts-functions!19](https://gitlab.com/ctbz/experts/backend/experts-functions/-/merge_requests/19), [experts-functions!18](https://gitlab.com/ctbz/experts/backend/experts-functions/-/merge_requests/18).
- Revisões do experts-nfs em prd: `00232-vqx` (antes), `00233-mqm` (incidente), `00234-9h7` (rollback). Revisões do html-to-pdf: `00012-9ls` (internal), `00013-l9v` (rollback).
- Cloud Logging: `contabilizei-experts-prd` (experts-nfs, html-to-pdf) e `atendimento-canais-prd` (atendimento-canais-admin-prd).
- Pub/Sub: métricas `dead_letter_message_count` e `num_undelivered_messages`.
- Banco: `prd_experts_experts_nfs` (leitura), tabelas `nota_cancelada`, `avaliacao_confianca`, `ticket_jira`, `nota_fiscal`, `lote_massivo` e `nota_recorrente`.
- Firestore: `copilot_actions` (`contabilizei-crm`) e `auditoria` (`atendimento-canais-prd`, banco `canais-admin`).
- AIDA: relato do Leandro Cechinel no chat do time.
- Artefato da solução de ingress: https://claude.ai/artifact/Hr9gKLKrWs2psRyj5LWLAw
