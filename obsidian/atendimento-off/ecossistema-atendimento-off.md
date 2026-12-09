---
name: ecossistema-atendimento-off
description: "Como funciona o Atendimento OFF (IA no Zendesk para e-mail/formulário/API): serviços IO, OFF e aida-back, caminho da mensagem, espera 15-30 min, filtros da PREPARE, escada pública x privada, flags do ConfigCat, tags sys_ia_off_* e armadilhas"
metadata:
  type: reference
tags:
  - atendimento-off
  - contador-inteligente-off
  - inbound-outbound-ai
  - aida-back
fonte: "artefato [[atendimento-off-contabilizei]] (conferido no código da master em 09/12/2026) · contador-inteligente-off docs/mapa-ecossistema.md"
atualizado_em: 2026-12-09
---

# Ecossistema do Atendimento OFF

Retrato de 09/12/2026, tirado do artefato [[atendimento-off-contabilizei]]. Os valores de flags mudam: consultar sempre o ConfigCat (config "Atendimento OFF") e o `docs/mapa-ecossistema.md` do `contador-inteligente-off`.

## ON x OFF

- **ON**: conversa ao vivo (WhatsApp, chat). **OFF**: ticket assíncrono no Zendesk.
- O OFF atende tickets criados por **e-mail, formulário web, API, serviço web e acompanhamento de ticket fechado**. WhatsApp, Mensagens e Web Widget são descartados antes, num filtro da assinatura Pub/Sub do IO.
- O ON alimenta o OFF: o `aida-back` abre tickets pela API (formalização fora do horário, serviços adicionais, cancelamento, declarações, resultados). Se cair numa fila atendida, segue o caminho do OFF.

## Serviços (GCP `aida-prd` / `aida-stg`)

| Serviço | Papel |
| --- | --- |
| `inbound-outbound-ai` (IO) | Recebe webhooks do Zendesk, guarda ticket/comentários/anexos (bucket `aida-files-prd`, Firestore `inbound-outbound-ai`), publica o contexto para o OFF; na volta traduz a resposta em comando de gravação. Importa/reprocessa tickets. Sem regra de negócio. |
| `contador-inteligente-off` (OFF) | Núcleo: filtros, espera, agentes em Google ADK, pública x privada, Score LLM, JUMP, acompanhamentos. Estado e auditoria no Firestore `contador-inteligente-off`. |
| `aida-back` | Backend de IA compartilhado com o ON: classificação de temas, Jarvis + base de conhecimento, temperatura, guardrails, transferência, transcrição de anexos, pré-checks da empresa. Chamado por HTTP pelo OFF. |
| `atendimento-zendesk` (outro time, projeto `contabilizei-crm`) | Único que grava no Zendesk (comentário, tags, status). |

## Caminho da mensagem

1. Zendesk → tópico `zendesk-webhooks-comments` (projeto `contabilizei-crm`; há também tickets e CSAT).
2. IO → `inbound-outbound-ai-comment-events` (também `-ticket-updates` e `-csat-events`) → OFF.
3. OFF: Cloud Task **PREPARE** (fila `contador-inteligente-off-prepare`, 1 tentativa) roda os filtros e consulta o aida-back (temas, temperatura, pré-checks). Se passar, a IA assume o ticket com a tag `sys_ia_off_aguardando`.
4. Cloud Task **PROCESS** (fila `contador-inteligente-off-process`, até 4 tentativas) 15 a 30 min depois (sorteado): confere se nada mudou e chama o Jarvis (guardrails, transferência).
5. OFF → `inbound-outbound-ai-aida-responses` → IO monta a gravação com autor "Contador Inteligente" → `atendimento-zendesk-atualizar-ticket` (`contabilizei-crm`).
6. atendimento-zendesk grava tags + comentário público ou nota interna; o status vai 10 s depois numa segunda gravação, ou por tags de ação (`gravacao_por_tags_de_acao_enabled`) que disparam gatilhos do Zendesk.
7. Recusas do Zendesk (401, 404, 422) voltam ao OFF pela assinatura `contador-inteligente-off-recusas-zendesk-sub` e ficam na auditoria.

## Unidade = interação (mensagem), não ticket

Cada mensagem pública do cliente é uma interação com filtros, resposta e auditoria próprios. Comentário de analista, nota interna e mensagem automática não acionam a IA. Se a IA respondeu em público e depois um humano respondeu, a IA não volta ao ticket. Métricas contam mensagens: `contabilizei-data.aida_prd_trusted.mensagens_off` tem uma linha por mensagem do cliente.

## Espera de 15 a 30 min

- Proposital, para ter ritmo de analista. A IA assume já na entrada.
- No fim, a resposta é descartada se chegou outra mensagem pública, se o ticket foi atribuído a outra pessoa ou mudou para grupo não atendido (a mensagem nova começa a própria espera).
- Se a IA não responder em ~1 h, automação do Zendesk tira a IA do ticket (`sys_ia_off_sem_resposta`).
- **Sem espera**: ticket importado/reprocessado, cliente Experts, JUMP, cliente inativo e FUP-ASA.

## Filtros (PREPARE, em ordem; o primeiro que barra encerra)

1. Chave geral `contador_inteligente_off_enabled` (ConfigCat)
2. Canal (e-mail, formulário, API, serviço web, acompanhamento de fechado)
3. Mensagem pública
4. Autor é o cliente
5. Experts: só com o rollout de Experts ligado, sempre privado
6. Grupo em `allowed_zendesk_groups` (sem grupo barra, salvo triagem sem grupo ligada)
7. Tags/remetentes bloqueados (`blocked_zendesk_tags`, `blocked_emails`, noreply)
8. Status novo ou aberto (pendente só no FUP-ASA e na solicitação de serviço do CFF Corrente; em espera só na janela do JUMP)
9. IA não substituída por humano
10. Anexos: pelo menos um de tipo aceito (imagem JPG/PNG/WebP, PDF, XML, TXT, CSV, MP4, XLSX convertida; o IO abre ZIP e descarta OFX, assinaturas e imagens minúsculas)
11. Sem humano atribuído (com política, segue como copiloto, só nota interna)
12. CNPJ identificado (e-mail com várias empresas fica sem resposta; sem CNPJ, no 1º contato vai a resposta padrão de LGPD e resolve)
13. Cliente ativo (inativo só por rota própria; na fila de cobrança só inativo por inadimplência)
14. Temperatura não alta (senão `sys_ia_off_temperatura_alta` e volta ao analista)
15. Tema aceito pelo classificador
16. Pré-checks da empresa (crítico, em abertura, migração em rascunho, comércio com tema fiscal, blocklist)
17. Acompanhamento (tag `acompanhamento` barra se o original está em fila não atendida ou se humano respondeu por último)

`pre_filter_policies` pode deixar certos pré-filtros seguirem, com teto de visibilidade.

**Temas aceitos**: impostos, notas fiscais, pró-labore, pendências do Simples/Lucro Presumido, declarações e documentos, contas e extratos bancários, informe de rendimentos e IR, pendências contábeis, mensalidade, certificado digital, acesso e plataforma, serviços adicionais, saudação; e do Contabilizei Bank: abertura de conta, app, cartões, extratos e transações, câmbio, fintech e integrações, débito automático e cobrança, troubleshooting.

## Pública x privada (escada: qualquer degrau rebaixa, nenhum promove)

1. Experts → sempre privada.
2. Anexo → só casa com regra que tenha `allow_attachments`.
3. `public_response_rollout_rules` por grupo e subtema: a primeira que casa decide (pode trazer status, ex: resolvido); modo `shadow` registra o que seria público e envia privado; sem regra, privado.
4. `public_responses` desligada → tudo privado.
5. Teto privado: política de pré-filtro com teto privado ou analista atribuído.
6. Score LLM (`score_gate` na regra): juízes avaliam; bloqueio ou erro rebaixa para privado.

Privada = nota interna com a resposta sugerida, a IA solta o ticket para a fila do time.

## Flags (ConfigCat, config "Atendimento OFF")

| Flag | Para que serve | Desligada/vazia/erro |
| --- | --- | --- |
| `contador_inteligente_off_enabled` | liga o OFF | nada é atendido |
| `allowed_zendesk_groups` | grupos atendidos | barra tudo |
| `public_response_rollout_rules` | grupos/subtemas com resposta pública e status | privado |
| `public_responses` | chave geral da pública | tudo privado |
| `pre_filter_policies` | pré-filtros que seguem, com teto | pré-filtros barram |
| `blocked_zendesk_tags`, `blocked_emails` | bloqueio | em erro, não bloqueia |
| `gravacao_por_tags_de_acao_enabled` | status por tags de ação (por ticket) | segunda gravação 10 s depois |
| `on_offer_enabled`, `jump_*` | oferta de continuar no WhatsApp (JUMP) | sem oferta |

## Tags no Zendesk

- `sys_ia_off_aguardando` — IA é a responsável e deve resposta neste ciclo
- `sys_ia_off_sem_resposta` — ~1 h sem resposta, automação tirou a IA
- `sys_ia_off_acao_*` — pede ao Zendesk aguardar cliente, colocar em espera ou encerrar
- `sys_ia_off_temperatura_alta` — cliente irritado, devolvido a humano
- `sys_ia_off_cliente_pediu_humano` — cliente pediu humano
- `sys_ia_off_jump_*` — oferta JUMP
- `ia_fup_*`, `ia_asa_finalizado` — acompanhamento de serviço adicional (FUP-ASA)

## Armadilhas

- `allowed_zendesk_groups` ignora espaços nas pontas do nome, mas `public_response_rollout_rules` compara o nome exato: grupo com espaço sobrando passa no filtro e sai sempre **privado**.
- Grupo fora da lista: a IA não assume; se o ticket entrar depois numa fila atendida, a mensagem é reprocessada.
- `blocked_*` em erro **não** bloqueia (fail-open), ao contrário de `allowed_zendesk_groups` (fail-closed).

Relacionadas: [[links-e-acessos-atendimento-off]], [[_aida-back-indice|aida-back]], [[atendimento-off-contabilizei]].
