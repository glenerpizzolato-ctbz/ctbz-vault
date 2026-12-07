---
name: plano-pendencias-cliente
description: "Plano da API de pendências do cliente por ticket (PRD-180705): fluxograma ticket → CNPJ → Painel (cliente_resumo) e Central de Rotinas em paralelo → montagem; regra de cada um dos 22 itens, sobreposições, estados das fontes e as diferenças do plano em relação ao pedido da relatora"
metadata:
  type: reference
tags:
  - artefatos
  - atendimento-zendesk
  - pendencias
link: https://claude.ai/artifact/UPnMZqx3RmSQjZP4w1NFyM
arquivo: arquivos/plano-pendencias-cliente.html
criado_em: 2026-12-07
atualizado_em: 2026-12-07
retrato: "atendimento-zendesk master 7fece4c12 (04/12/2026); planilhas Pendencias - Tela ZD e Regra de alertas - Painel do Assessor e PDF da Central de Rotinas lidos em 07/12/2026"
---

# Plano da API de pendências do cliente (PRD-180705)

A página mostra o fluxograma de onde sai cada pendência, a tabela dos 22 itens com a regra exata (coluna do `cliente_resumo` ou campo do JSON da Central) as sobreposições, os estados das fontes com os HTTP da API, o contrato proposto, os 6 MRs a tabela `zendeskapp_dados_cliente_catalogo` e 7 diferenças em relação ao pedido (quem guarda título e nível, Painel sem PARCIAL, campos novos, certificado AQUISICAO, DETRATOR_2_CICLOS etc.).

Conclusão: tudo fica no atendimento-zendesk; sem empresas inativas (o card não pede), e o botão Avisos Críticos precisa contar pela mesma montagem.

Atualizar quando a relatora responder os itens "Alinhar" ou quando o contrato mudar no MR.

Relacionado: [[PRD-180705]], [[plano-api-avisos]], [[fontes-dados-cliente]], [[_atendimento-zendesk-indice|atendimento-zendesk]].

Histórico: 07/12/2026 v2 — o catálogo voltou para tabela (`zendeskapp_dados_cliente_catalogo`, banco principal via Prisma), que atende os critérios 5 e 23; saíram as diferenças de catálogo e de contagem de impostos.
07/12/2026 v3 — empresas inativas removidas do plano (o card não pede) e as diferenças reescritas em linguagem direta (7 restantes).
07/12/2026 v4 — decididos: título e nível na tabela (API manda prontos; PRD-180706 se ajusta) e Painel sem PARCIAL (a leitura única falha inteira: os 8 alertas somem e a Central aparece, `completo: false`).
07/12/2026 v5 — a seção de diferenças virou "O que falta alinhar" e ficou só com DETRATOR_2_CICLOS; decisões tomadas saíram da página (estão na nota do PRD). Certificado AQUISICAO não aparece.
07/12/2026 v6 — DETRATOR_2_CICLOS confirmado nos dados (só "DETRATOR RECORRENTE"); seção de pendências de alinhamento removida, nada mais a alinhar.
