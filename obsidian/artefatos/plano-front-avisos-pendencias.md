---
name: plano-front-avisos-pendencias
description: "Mapa da área Avisos e Pendências no app Dados do Cliente (PRD-180706): tela do protótipo interativa com a marca da rota em cada bloco e fluxograma que acende o caminho do dado até a origem; estado do back (em prd desde 07/12), contratos, erros por bloco, plano do front e riscos"
metadata:
  type: reference
tags:
  - artefatos
  - zendeskapp-dados-basicos-cliente
  - pendencias
  - avisos-e-mensagens
link: https://claude.ai/artifact/ELJ3TuTvD87gj5RtpH9TTA
arquivo: arquivos/plano-front-avisos-pendencias.html
html_share: https://html-share.ctbz.com.br/h/zendeskapp-dados-cliente-avisos-pendencias (v1 pela skill em 07/12/2026, título "Aplicativo Zendesk - Dados Cliente - Avisos e Pendências", visibilidade Empresa)
criado_em: 2026-12-07
atualizado_em: 2026-12-07
retrato: "atendimento-zendesk master 906f6a1ac (deploy prd 07/12 18:19 UTC) e develop f2b87782e; k8s-configmap !477; MR !14 do app; protótipo V3 anexo ao PRD-180706"
---

# Plano do front de Avisos e Pendências (PRD-180706)

A página abre com a tela do protótipo V3 clicável (Tela 1 e Tela 2, três clientes de exemplo e simulação de OK, parcial, carregando e erro por rota). Cada bloco traz a marca da rota que o alimenta (P pendências, M mensagens, E especificidades, !14 o que já existe) e, ao clicar, o fluxograma ao lado acende o caminho: bloco → rota no Kong → passos no atendimento-zendesk (tickets → CNPJ, catálogo, Painel, Central de Rotinas, avisos_mensagens, Zendesk, contexto do cliente, getByCnpj, relacionamento-service) → origem do dado. Embaixo: estado dos MRs, contratos das três rotas, erros por bloco, pontos de alteração no app, riscos e o que falta decidir.

Conclusão: o back está pronto e em prd (!303, !304, !305 e !477 mergeados em 07/12, E2E 21/21 na PRD-181299); falta o front (F1 a F5) encadeado no MR !14. As três rotas usam a mesma base URL do app, e as especificidades vêm pelo proxy do hub-eficiencia, sem Kong legado nem chamada ao crm-web no front.

Atualizar quando o front abrir os MRs ou quando as decisões abertas (aba do atendente, N do cabeçalho, base no !14) forem tomadas. O Reputacional saiu do artefato em 07/12: o card não o pede (a rota de especificidades ainda devolve `reputacionais`).

Relacionado: [[PRD-180706]], [[PRD-180705]], [[plano-pendencias-cliente]], [[testes-e2e-avisos-mensagens]], [[_zendeskapp-dados-basicos-cliente-indice|zendeskapp-dados-basicos-cliente]], [[_zendeskapp-warnings-and-messages-indice|zendeskapp-warnings-and-messages]].

Histórico: 07/12/2026 v2 — especificidades passaram de "a criar" para "resgatar". 07/12/2026 v3 — tela interativa com marcas de origem e fluxograma do dado; back entregue e em prd.
