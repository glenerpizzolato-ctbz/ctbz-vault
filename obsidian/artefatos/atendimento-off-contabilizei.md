---
name: atendimento-off-contabilizei
description: "Artefato Atendimento OFF Contabilizei (recebido do time novo): guia visual narrado de como a IA responde tickets de e-mail/formulário/API no Zendesk - caminho Zendesk → IO → OFF → aida-back → atendimento-zendesk, filtros, espera, pública x privada, flags, tags, links e acessos"
metadata:
  type: reference
tags:
  - artefatos
  - atendimento-off
  - contador-inteligente-off
  - inbound-outbound-ai
  - aida-back
link: https://claude.ai/artifact/6iPrupmQY1bgmTJNq2sp5J?sk=F-cxoZfjypw9BO_i_3YaMA
arquivo: arquivos/atendimento-off-contabilizei.html
slug_artefato: 2e4546b3-3931-4a84-8c2b-0f0246c03535
autoria: "outro time (não é do usuário; compartilhado com a org)"
criado_em: 2026-12-09
atualizado_em: 2026-12-09
retrato: "versão 1796842781-1b88 do artefato · conteúdo conferido pelo autor no código da master do contador-inteligente-off em 09/12/2026"
---

# Atendimento OFF Contabilizei

Link: https://claude.ai/artifact/6iPrupmQY1bgmTJNq2sp5J?sk=F-cxoZfjypw9BO_i_3YaMA (artefato de outra pessoa, compartilhado com a org; não dá para republicar no mesmo link). Cópia do HTML: [arquivos/atendimento-off-contabilizei.html](arquivos/atendimento-off-contabilizei.html) — só o `index.html`; os 12 áudios da narração (`audio/01..12.mp3`) ficaram só no artefato.

## O que mostra

- Linha interativa da mensagem (Zendesk → IO → filtros → espera → Jarvis → pública/privada → gravação) com 6 cenários (respondida, analista comenta, grupo fora, cliente irritado, nova mensagem na espera, regra manda privado).
- ON x OFF e canais atendidos; "a unidade é a interação"; a espera de 15–30 min; os 17 filtros em ordem e os temas aceitos; a escada pública x privada; diagrama de sequência com os tópicos; como a mensagem chega ao cliente e as tags; flags do ConfigCat; links e acessos. Tem narração em áudio por capítulo.

## Conclusão principal

O OFF (`contador-inteligente-off`) decide tudo e nunca escreve no Zendesk: entra e sai pelo IO (`inbound-outbound-ai`) por Pub/Sub, chama o `aida-back` por HTTP, e quem grava é o `atendimento-zendesk`. A resposta é sempre "rebaixável" para nota interna e nunca promovida. Resumo em texto em [[ecossistema-atendimento-off]] e links em [[links-e-acessos-atendimento-off]].

## Quando atualizar

Quando o autor publicar versão nova (conferir com `get_artifact`) ou quando o `docs/mapa-ecossistema.md` do OFF mudar fluxo, filtros, flags ou tags.

Relacionadas: [[_atendimento-off-indice|Atendimento OFF]], [[_aida-back-indice|aida-back]].
