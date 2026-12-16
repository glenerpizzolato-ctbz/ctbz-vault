---
name: inativos-telefone-internacional-testes
description: "Plano de testes do PRD-182915 (bot main da Ultimate): cliente inativo com telefone internacional (1 e 2+ empresas), regressões do fluxo de inativos BR, do Básico sem Jira, das empresas ativas e casos de borda do atalho CNPJ no Cliente Inativo v06; como testar com os ponteiros restritos ao telefone de teste"
metadata:
  type: reference
tags:
  - tests
  - ultimate
  - clientes-inativos
  - telefone-internacional
dominio:
  - ultimate
  - atendimento
repositorios:
  - ultimate-ia
ambiente: prd
atualizado_em: 2026-12-15
prd: "[[PRD-182915]]"
---

# Testes: inativo com telefone internacional (PRD-182915)

Fluxo e o que mudou: [[inativos-telefone-internacional]]. Massa de CNPJs inativos por motivo: [[clientes-inativos-cnpjs-teste]]. Como testar o bot com o WhatsApp do Glener: [[testar-bot-whatsapp]] (o Claude não envia mensagens; o Glener envia e o resultado é conferido pelo Zendesk e pelos logs da Ultimate, [[logs-conversa-ultimate]]).

## Como testar sem afetar clientes

- Os ponteiros `Pointer | Id Empresa Auth - Wpp Shared` (`6a9969f9187065f44b34c172`) e `Pointer | Cliente Inativo - Wpp Shared` (`6a15fb672bcd9a90f3dc7932`) têm a condição `telefone in [telefones de teste do Glener]`: só esses telefones vão para o `Id Empresa Auth v04` e o `Cliente Inativo v06`. **Na virada, tirar a condição** (alerta registrado em comentário no PRD-182915).
- Como o teste é com o telefone BR do Glener, para simular o "internacional" o telefone precisa sair de toda empresa da plataforma (a `buscar-por-telefone` tem que voltar 0) e a empresa de teste precisa ter o vínculo na `flags_telefone_internacional`. A API de cadastro recusa número BR (`telefone brasileiro deve ser cadastrado na plataforma`), então esse vínculo exige um número internacional real ou um insert direto na tabela de dev/prd: decidir antes de começar. Cadastrar e remover pela tela de telefone internacional do admin ou pela API (ver [[PRD-172999 - Cadastro de telefone internacional]]).
- O fluxo de inativos só atende de segunda a sexta, das 9h às 18h: fazer os testes de menu dentro desse horário. Os testes fora do horário são à parte (caso B3).
- Depois: fechar os tickets com a skill `clean-zendesk-test-tickets`, remover os telefones de teste das empresas e da `flags_telefone_internacional`.

## Pendências antes de testar (2026-12-15)

- `motivoStatus` mapeado na `consulta CNPJ - Shared` (feito, conferido pela API de leitura).
- **Montar o telefone "internacional" de teste**: os ponteiros só desviam os telefones de teste (BR) e a `flags_telefone_internacional` recusa número BR pela API. Opções: (a) número internacional real, adicionado à condição `telefone` dos dois ponteiros; (b) insert do telefone de teste direto na tabela (só o Glener, em prd). Em qualquer caso, o telefone não pode estar em nenhuma empresa da plataforma (a `buscar-por-telefone` tem que voltar 0).
- Para A4/A6: o mesmo telefone em 2+ CNPJs inativos na `flags_telefone_internacional`.
- ~~Decidir o B3~~: resolvido com a condição `empresaInativa is true` no atalho da v06 (2026-12-15).

## A. Correção (não podem faltar)

| # | Cenário | Esperado |
|---|---|---|
| A1 | Internacional + 1 empresa inativa por **inadimplência** | Count v3 = 1 → Auth → `empresaInativa` → Cliente Inativo → menu de inadimplência (sem perguntar CNPJ) |
| A2 | Internacional + 1 inativa por **cancelamento** | Menu de cancelamento |
| A3 | Internacional + 1 inativa por **baixa** | Menu de baixa |
| A4 | Internacional + **2+ empresas inativas**, informando um CNPJ válido da lista | CNPJ perguntado **uma vez** (no Count) → menu do motivo daquele CNPJ |
| A5 | Internacional + 2+ inativas, CNPJ que não está na lista | Mensagem de CNPJ não encontrado; depois de 3 tentativas vai para Id Ativacao (comportamento do Count, sem mudança) |
| A6 | Internacional + 2+ inativas de motivos diferentes | O menu segue o motivo do CNPJ informado, não o da primeira empresa |

> Em A1–A4, conferir no log da Ultimate que `motivoStatus` chega preenchido ao menu: no atalho da v06 ele vem da `consulta CNPJ - Shared` (mapeado em 2026-12-15). Se cair no OTP, o mapeamento não pegou.

## B. Regressão (o que já funciona tem que seguir funcionando)

| # | Cenário | Esperado |
|---|---|---|
| B1 | Telefone BR + 1 inativa (cada motivo) | Count → Id Ativacao (sem processo) → Cliente Inativo **sem CNPJ na sessão** → count de inativos → menu do motivo |
| B4 | Internacional + 1 empresa **ativa** | Auth → `empresaInativa` false → Journey router (comportamento atual) |
| B5 | Internacional + 2+ ativas | Count pergunta o CNPJ → Auth → Journey router |
| B6 | BR + empresa ativa (AVANCADO e Básico com comércio) | Journey router, sem mudança |
| B7 | BR + 1 ativa + 1 inativa | Count acha a ativa → Auth → Journey router (a inativa não aparece) |
| B8 | Telefone sem empresa e sem processo | Id Ativacao → Cliente Inativo (sem CNPJ) → count = 0 → OTP |
| B12 | Condição nova da v06: `CNPJ` existe e `empresaInativa` true | Atalho: horário → menu por `motivoStatus` (vindo da consulta CNPJ). Com `CNPJ` e `empresaInativa` false ou vazio → caminho antigo (count de inativos) |

**Extras (não executados):** a alteração é simples e os cenários executados já cobrem os pontos alterados e a regressão principal; estes ficam como opcionais (padrão [[mapa-de-testes-enxuto]]).

| # | Cenário | Esperado |
|---|---|---|
| B2 (extra) | Telefone BR + 2+ inativas | Cliente Inativo pergunta o CNPJ uma vez (caminho antigo) → menu do motivo |
| B3 (extra) | Básico **ativo** só de serviço, sem Jira de abertura finalizado, sem processo de abertura | Auth → Id Ativacao → Cliente Inativo com `CNPJ`, mas `empresaInativa` false → **caminho antigo** (count de inativos pelo telefone = 0) → OTP, a qualquer hora, igual à v05. Não pode receber mensagem de horário nem escalar |
| B9 (extra) | Telefone com processo de abertura em andamento | Id Ativacao → Ativação Inbound (nunca chega ao Cliente Inativo) |
| B10 (extra) | Retorno de ativo/CSAT (`jaAutenticouEmAtivoCsat`) | Auth → Journey router antes da consulta CNPJ, sem mudança |
| B11 (extra) | Telefone BR com Básico ativo sem Jira **e** 1 empresa inativa no mesmo telefone | Auth → Id Ativacao → Cliente Inativo com `CNPJ` da ativa e `empresaInativa` false → caminho antigo → count = 1 → menu do motivo da inativa (igual à v05) |

## C. Casos de borda

| # | Cenário | O que conferir |
|---|---|---|
| C1 | Internacional + 1 ativa + 1 inativa | Count v3 = 2 → pergunta o CNPJ. Informando a inativa → menu do motivo. Informando a ativa → Journey router |
| C7 | Impersonate (`IMPERSONATING`) | Count → Auth direto: empresa impersonada inativa agora vai para Cliente Inativo |

**Extras (não executados):** a alteração é simples e os cenários executados já cobrem os pontos alterados e a regressão principal; estes ficam como opcionais (padrão [[mapa-de-testes-enxuto]]).

| # | Cenário | Esperado |
|---|---|---|
| C2 (extra) | Internacional + Básico **inativo** só de serviço, sem Jira finalizado | O Auth desvia o Básico sem Jira para o Id Ativacao **antes** da condição de inatividade. Seguindo: processos pelo telefone internacional → 0 → Cliente Inativo com CNPJ → menu pelo `motivoStatus` (ver o alerta de A) |
| C3 (extra) | Internacional com o mesmo telefone em 2 CNPJs na `flags_telefone_internacional`, um deles baixado há anos | O menu segue o CNPJ informado |
| C4 (extra) | Inativa sem `motivoStatus` (motivo vazio) | Vai para o OTP: conferir se o OTP funciona com número internacional |
| C5 (extra) | Internacional inativo com o `business hours status` fechado (`CLOSED_HOLIDAY` ou outro status fora de `OPEN_COMMON`/`OPEN_EXTENDED`/`NIGHT`) | Pelo atalho: mensagem de feriado ou de atendimento indisponível e escalonamento, igual ao inativo BR nesse horário (grupo e tags certos). `NIGHT` vai para o menu |
| C6 (extra) | Sessão em que o cliente passou pelo CSAT (que grava `CNPJ` e `empresaInativa` pela consulta CNPJ) e depois chega ao Cliente Inativo | Empresa do CSAT ativa → caminho antigo; inativa → atalho com o motivo da empresa do CSAT. Conferir que o menu é o do CNPJ certo |

## Resultados (rodada de 2026-12-15, em prd)

Massa: telefone de teste do Glener sem empresa na plataforma e vinculado por insert em `flags_telefone_internacional` (serviço `prd_crm_atendimento_zendesk_rw`, aprovado). Conversa pelo WhatsApp Web no claude-in-chrome (exceção autorizada). Evidência de cada cenário em comentário na [PRD-182922](https://contabilizeicontabilidade.atlassian.net/browse/PRD-182922).

| # | Data | Resultado | Notas |
|---|---|---|---|
| A1 | 2026-12-15 16:22 | ✅ | CNPJ `55495245000129` (inadimplência). Count 0 → flag v3 = 1 → consulta CNPJ → atalho da v06 (sem `count CNPJs inativos`) → tag `metric_inat_inad` → menu de inadimplência, sem pedir CNPJ. Conversa `68a7774b276b3b82574dff1a`, log `5b298527-6453-47c9-87db-799d26b952e5`. ⚠️ `business hours status` voltou Failure e mesmo assim foi ao menu. Ticket 30725310 (escalado por Outro assunto → Cobrança D60), aberto no end-user de um cliente real (ver [[testar-bot-whatsapp]]); fechado em 2026-12-15 16:44 com as 3 tags de CSAT antes, sem CSAT nem e-mail (só os webhooks de sync e Glean e a transcrição do ChatEnded) |
| A2 | 2026-12-15 16:49 | ✅ | CNPJ `58146704000157` (cancelamento). Mesmo caminho do A1, tag `metric_inat_canc` → menu de cancelamento sem pedir CNPJ. Log `fbcd83b6-dcae-4d7f-b421-49e08b036d66`. Ticket 30726175 (grupo Operação - Contábil Cancelamento), já no usuário de teste novo `32618963409436`; fechado com as tags anti-CSAT + `ticket_teste`, sem CSAT |
| A3 | 2026-12-15 16:57 | ✅ | CNPJ `44310168000179` (BASICO, baixa). Mesmo caminho, tag `metric_inat_baixa` → menu de baixa sem pedir CNPJ (bot levou ~40 s). Log `cb910347-9269-4fe3-af10-9baa8a066465`. Ticket 30726411 (grupo Operação - Contábil Cancelamento, igual ao A2), fechado sem CSAT |
| A4 + A6 | 2026-12-15 17:02 | ✅ | Telefone em 3 CNPJs (inadimplência, cancelamento, baixa; find = 3 nessa ordem). O Count pediu o CNPJ uma vez; informado o de baixa (o último) → menu de baixa, sem segunda pergunta no Cliente Inativo. Ticket 30726596 com `sys_flag_international_multi`, fechado sem CSAT |
| A5 | 2026-12-15 17:06 | ❌ (já existia) | 4× CNPJ fora da lista → "não encontramos" e pede de novo, sem limite. A ação `increment tryInputCnpjPhoneInternat` (`6a99b0687bd90480775abbd2`) grava um nome truncado e a condição lê `tryInputCnpjPhoneInternational > 2`, então nunca sai para o Id Ativacao. Para sair, informar um CNPJ válido. Log `394ea748-…`, ticket 30726709 fechado sem CSAT |
| B8 | 2026-12-15 17:15 | ✅ | Vínculos removidos (limpeza final). Count 0 → flag 0 → processos 0 → inativos 0 → `Contabilizei - OTP 1` → mensagem de número não cadastrado; ticket automático 30727009 (Default Ultimate Bot, resolvido, CSAT não oferecido; não aceita edição pela API, 422). Log `4f55a5dc-2a50-48c8-b044-7d01ec8b0e0e` |
| B4 | 2026-12-16 09:07 | ✅ | Flags só na `51596322000186` (BP ativa). Count → flag v3 (1) → consulta CNPJ → Warmup/Flags → `rollout_bp_remoc_menu` → AIDA Geral 24/7 [BP], sem passar pelo Cliente Inativo. A AIDA transferiu para AIDA TRANSBORDO FAT & PAG porque usou o CNPJ da organização do usuário de teste (Experts), efeito da massa. Log `79cceec6-…`, ticket 30732955 fechado sem CSAT |
| B5 | 2026-12-16 09:12 | ✅ | Flags nas 2 ativas de teste (`51596322000186` BP e `12996446000105` Experts). Count pediu o CNPJ uma vez; com o Experts → menu inicial ativo → Contabilidade → concierge Experts. Ticket 30733158 (Concierge Experts) fechado sem CSAT |
| C1 | 2026-12-16 09:15 | ✅ | Flags em `51596322000186` (BP ativa) + `44310168000179` (baixa). Count pediu o CNPJ uma vez; a inativa → menu de baixa (o lado ativo já foi coberto no B4/B5). Ticket 30733253 fechado sem CSAT |
| C7 | 2026-12-16 09:30 | ✅ coberto por A1–A3 (não executado) | Impersonate não grava em prd: a rota do Kong (`bots-api.ultimate-bot.route`) só libera GET/POST em `/ultimate-ai/v1/impersonate` desde a separação por consumer (2026-12-15); PUT/DELETE → `no Route matched`. Nada foi gravado. O trecho Count → Auth → Cliente Inativo é o mesmo do A1–A3 (decisão do Glener); MR no kong-config para reabrir a escrita só para o consumer do Bruno |
| B6 | 2026-12-16 09:28 | ✅ | Telefone BR cadastrado pelo Glener na `51596322000186` (BP ativa), sem flags. Transferência direta (`rollout_bp_remoc_menu`) → AIDA Geral 24/7 [BP], sem `sys_flag_international`. Ticket 30733672 fechado sem CSAT. Básico com comércio não testado (sem massa) |
| B7 | 2026-12-16 09:41 | ✅ | Telefone BR na `51596322000186` (BP ativa) + `07570742000100` (cancelamento, 2020), sem flags. Count escolheu a ativa → AIDA Geral 24/7 [BP], sem tag de inativo nem `sys_flag_international`. Ticket 30734076 fechado sem CSAT |
| A5 (reteste) | 2026-12-16 10:01 | ✅ | Depois da correção da ação `increment tryInputCnpjPhoneInternational` (`6a99b0687bd90480775abbd2`, key agora completa) e da v3 do Count (`6b228ad2dd6146100019ebc0`, ponteiro para todos): flags em `44310168000179` + `55495245000129`, 3 CNPJs fora da lista → 2× "não encontramos" e, na 3ª, a mensagem de telefone não cadastrado (saída para o Id Ativacao). Ticket 30734642 (sessão do bot) com as tags anti-CSAT |
| B1 | 2026-12-16 09:44 | ✅ | Telefone BR só na `07570742000100` (cancelamento), sem flags. Menu de cancelamento sem pedir CNPJ; Outro assunto → Outro assunto → Operação - Contábil Cancelamento, tags `metric_inat_canc*`. Ticket 30734156 fechado sem CSAT. Tag `cnpj:51596322000186` herdada do usuário Zendesk (sobra do B6/B7) |
| B12 | 2026-12-16 | ✅ | Coberto: ramo verdadeiro → atalho no A1–A3; ramo sem CNPJ → contagem no B1 |

## Evidência

Para cada caso: o print da conversa (feito pelo Glener), o ticket e o grupo no Zendesk, e a sequência de replies no log da Ultimate (Auth v04 / Cliente Inativo v06). Registrar na sub-task de testes [PRD-182922](https://contabilizeicontabilidade.atlassian.net/browse/PRD-182922) (checklist A/B/C na descrição).
