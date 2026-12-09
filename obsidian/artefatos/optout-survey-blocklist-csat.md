---
name: optout-survey-blocklist-csat
description: "Antes (blocklist por CNPJ no experts-service) x depois (opt-out SURVEY por endereço no contato-service) do bloqueio de CSAT, caso a caso dos 5 CNPJs da antiga blocklist e o plano de requisições (empresa, contato, opt-out em lote, conferência)"
metadata:
  type: reference
tags:
  - artefatos
  - contato-service
  - opt-out
  - csat
link: https://claude.ai/artifact/SwNjoyKcEJTG4DQfBVXxbG
arquivo: arquivos/optout-survey-blocklist-csat.html
criado_em: 2026-12-09
atualizado_em: 2026-12-09
retrato: "contato-service origin/master 2cd5257; núcleo e outras sócias executados em prd em 09/12/2026, 15 opt-outs; card PRD-182047 concluído (3 empresas, 4 contatos, 8 opt-outs item a item: o /optouts/batch é bloqueado pelo WAF da Azion, ver [[azion-waf-bloqueia-body]]); bloco extra pendente"
---

# Blocklist do CSAT → opt-out SURVEY

O que a página mostra: o fluxo antes (motor de CSAT do experts-service parando em `blocklist.includes(CNPJ)`) e depois (survey-service → worker do atendimento-zendesk/email-service → opt-out `SURVEY` no contato-service), a tabela do que muda (granularidade, quem registra, pré-requisito, canais, contato novo, NPS), o caso de cada um dos 5 CNPJs e as 5 requisições em ordem com bodies copiáveis (CPF, telefone e e-mail mascarados; os completos ficam no `plano-requisicoes.md` da pasta da demanda no BahCode).

Conclusão: o bloqueio passa de CNPJ para endereço. São 8 opt-outs (WhatsApp + e-mail do sócio responsável) em 4 CNPJs, depois de cadastrar 3 empresas e 3 contatos (CPF da plataforma); o #5 já estava coberto. Fica em aberto incluir os outros sócios.

Atualizar quando: as requisições forem executadas (marcar o resultado), a decisão sobre os outros sócios sair ou o contrato das rotas mudar.

Relacionado: [[PRD-168944 - Cliente não quer receber pesquisa (CSAT e-ou NPS)]], [[optout-empresa-obrigatoria]], [[vincular-contato-empresa]], [[_contato-service-indice|contato-service]].
