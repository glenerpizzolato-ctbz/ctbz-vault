---
name: proposta-procuracao-prd-179479
description: "Resumo da proposta técnica (html-share do Henrique Aurelio, 14/12/2026) do PRD-179479: aviso de procuração e-CAC a vencer no Concierge Experts implementado só no canais-adk, lendo a elegibilidade do experts-nfs"
metadata:
  type: reference
tags:
  - concierge
  - canais-adk
  - experts-nfs
  - zendeskapp-concierge
  - PRD-179479
fonte: "https://html-share.ctbz.com.br/h/prd-179479-procuracao-concierge-canais-adk (v1, Henrique Aurelio, conferida na master de canais-adk, experts-nfs e zendeskapp-concierge em 14/12/2026)"
atualizado_em: 2026-12-14
---

# Proposta: aviso de procuração e-CAC a vencer no Concierge (PRD-179479)

Proposta técnica de um colega (html-share, épico `PRD-117320` Concierge Experts), usada como insumo para mapear o ecossistema em [[ecossistema-concierge]]. É **proposta para discussão**, não código mergeado. Os fatos do ecossistema que ela cita foram revalidados no código pelas notas dos repositórios.

## O que o card pede

Cliente Experts com procuração e-CAC vencida ou vencendo em até 60 dias: o Concierge atende, avisa uma vez e oferece a assessoria. Toda transferência leva nota interna ⚠ e a tag `procuracao_a_vencer`.

## Decisão proposta

- **Fonte do dado**: `GET {EXPERTS_NFS_URL}/v3/empresa/{cnpj}/elegibilidade` do experts-nfs (campos `data.possuiProcuracaoEcac` e `data.validadeProcuracaoEcac`, epoch ms, pode ser null), a mesma que o app do Concierge já usa. Alternativa descartada (plano B): campo novo no `GET /shared/v1/empresa/:cnpj` do bots-api, mapeado de `dadosAcesso` (risco de expor senhas de prefeitura; pendência S6 sobre o Datastore).
- **Só o canais-adk muda**; o app (`zendeskapp-concierge/src/javascripts/lib/procuracao-ecac.js`) já mostra "Venc. Procuração e-CAC: dd/mm/aaaa", "(vencida)" ou "Sem procuração". O BFF `atendimento-zendesk` só repassa (`…/concierge/actions/experts-nfs/v3/empresa/:cnpj/elegibilidade`). O experts-nfs guarda o resultado por 1 h; `DELETE` no mesmo caminho limpa o cache.
- O canais-adk já chama o endpoint no subagente de NF (`getElegibilidade` em `src/infra/clients/experts-nfs/experts-nfs.client.ts`, hook `src/application/hooks/notafiscal/elegibilidade.ts`), mas guarda só `status`/`motivo` de propósito: o payload vai cru para o prompt.

## Fluxo dentro do agente

1. `before-agent` do Concierge (1×/sessão, `Promise.allSettled` com bots-api empresa, flags de CD e memória do cliente) ganha a 4ª consulta, com teto de tempo (~1,5 s, mesmo orçamento do aviso de CD). Janela = validade ≤ hoje(SP) + 60 dias; grava `procuracao_a_vencer = 'true' | ''` e `procuracao_validade` (nunca vai ao prompt).
2. O código decide a janela; o modelo só vê o bloco ligado ou desligado.
3. O bloco entra pela `instruction` do agente **raiz** (`InstructionProvider`), não pelo `globalInstruction` nem pelo `instruction.md`: no ADK a instrução global vale para todos os subagentes (NF, NF exterior, CD).
4. `afterModel` novo no raiz: MESSAGE que cita "procuração" marca `procuracao_avisada = 'sim'`; ACTION `TICKET_UPDATE` com reason ≠ `USER_UNSATISFIED` ganha a linha ⚠ em `data.description` e a tag em `data.tags`. Reclamação não recebe nada; transferência de dentro de subagente sai sem nota (risco aceito).

## Regra da data (igual à do app)

Dia da validade lido em UTC; "hoje" em `America/Sao_Paulo`; vencida = dia < hoje; janela = dia ≤ hoje + 60; ausente/null/NaN → `sem_data`; falha → `erro`. `possuiProcuracaoEcac = false` está em aberto com o PM.

## Eventos e testes

- Eventos via `Metric.fromContext` para `ctbz_agents_metrics` (BigQuery): `procuracao_lookup`, `procuracao_aviso_enviado`, `procuracao_aviso_resposta`. Conferir colunas antes; migration em `migrations/bigquery/`.
- Gate do repo: `pnpm biome check`, `tsc`, `pnpm test:coverage` e Sonar local. Teste de conversa: duas instâncias locais do canais-adk (`pnpm dev`, master × branch) contra o experts-nfs de dev, sessão no agente `concierge_experts` com o roteiro T1–T17 do card; isolar efeitos (sem o zendesk-agents aplicar `TICKET_UPDATE` em ticket real).

## Arquivos que a proposta muda (canais-adk)

`experts-nfs.client.ts` (método `getProcuracaoEcac`), `src/domain/empresa/procuracao-ecac.ts` (novo), `src/application/hooks/concierge/before-agent.ts`, `src/application/agents/concierge-experts/procuracao-a-vencer.ts` + `.md` (novo), `src/application/agents/concierge-experts/index.ts`, `src/application/hooks/concierge/procuracao-after-model.ts` (novo), `src/application/hooks/notafiscal/envelopes-resposta.ts`, `src/domain/feature-flags/procuracao-aviso.switch.ts` (novo).

## Conferido no código e em dev (14/12/2026)

- **bots-api não tem o campo**: nem `procuracao` nem `dadosAcesso` aparecem em `src/` (master 54fff17). O caminho do card (H1 via `GET /shared/v1/empresa/:cnpj`) exige mudar o bots-api; o da proposta (experts-nfs) não.
- **experts-nfs já traz o dado**: `validadeProcuracaoEcac?: number | null` em `src/modules/common/contabilizei/empresa/dto/dados-empresa.ts`, e o app mostra a data em prd desde o PRD-178895 (25/11/2026).
- **Formato da resposta**: `{ data: { status, motivo, hasEmissorExterior, data: { plano, possuiProcuracaoEcac, validadeProcuracaoEcac, … } } }`. No canais-adk o `getElegibilidade` faz `result = data?.data ?? data`, então a validade fica em `result.data.validadeProcuracaoEcac`.
- **A empresa de teste `12996446000105` em dev está fora da janela**: `ELEGIVEL`, `EXPERT_ESSENCIAL`, `possuiProcuracaoEcac: false`, `validadeProcuracaoEcac: null` (GET com ID token do gcloud no `experts-nfs-416872398669` de dev). Para testar a conversa na janela é preciso um CNPJ de dev com validade ≤ hoje + 60 dias.
- **O Anexo A do card contradiz a R8**: ele põe os marcadores no `instruction.md`, que no código é o `globalInstruction` do Concierge (`conciergeGlobalInstruction` em `concierge-experts/index.ts`, herdado pelos subagentes NF, NF exterior e CD). O bloco tem que entrar por um `InstructionProvider` na `instruction` do agente raiz, como a proposta diz.

## Implementação (14/12/2026)

- MR draft [canais-adk !257](https://gitlab.com/ctbz/experts/atendimento-canais/canais-adk/-/merge_requests/257), na branch `feat/PRD-179479`. Segue a proposta: a data vem do experts-nfs, o bloco fica só no raiz (filtrado por `context.agentName` dentro da instrução global, para o prompt continuar idêntico byte a byte fora da janela, porque um `instruction` vazio no raiz acrescentaria `\n\n`) e nota e tag entram no `afterModel` antes da devolutiva da NF. Flag `PROCURACAO_AVISO_ENABLED`. Detalhes em `docs/concierge-experts.md` do repo.
- O card não sai de To-do sem Story Points (o Jira recusa a transição).

## Relacionadas

- [[ecossistema-concierge]] · [[planos-e-funcionalidades]] · [PRD-179479](https://contabilizeicontabilidade.atlassian.net/browse/PRD-179479)
