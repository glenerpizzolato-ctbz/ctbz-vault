---
name: prc-156728-basico-sem-jira-abertura
description: "BPMN do bot main da Ultimate mostrando por que, desde 2026-11-30, cliente Básico sem Jira de abertura finalizado (empresa migrada) cai no OTP e recebe 'número não cadastrado', com o antes e depois do reply Id Empresa Auth, evidências e correção proposta"
metadata:
  type: reference
tags:
  - artefatos
  - prc
  - ultimate
  - whatsapp
link: https://claude.ai/artifact/Vkp4yBhuXJYkRbvNnpvLuE
url: https://claude.ai/artifact/Vkp4yBhuXJYkRbvNnpvLuE
arquivo: arquivos/prc-156728-basico-sem-jira-abertura.html
criado_em: 2026-12-09
atualizado_em: 2026-12-09
retrato: "logs de conversa da Ultimate (bot main, conversas de 25/11 e 03/12), atendimento-api-gateway-prd e GKE prd, consultados em 2026-12-09"
---

# Básico sem Jira de abertura → "número não cadastrado" (PRC-156728)

Artefato: https://claude.ai/artifact/Vkp4yBhuXJYkRbvNnpvLuE (privado; HTML em `arquivos/prc-156728-basico-sem-jira-abertura.html`).

## O que mostra

- BPMN do bot `[prod] ctbz wpp main`: Init session → Ativos Router → Id Empresa Count → **Id Empresa Auth** → gateways "Plano Básico?" e "Jira de abertura finalizado?" → Flags + Journey router (caminho certo) ou Id Ativacao → Cliente Inativo → OTP → "número não cadastrado" (desvio novo, em vermelho). O caminho anterior a 30/11 aparece tracejado.
- Tabela do mesmo cliente em 25/11 (antes) e 03/12 (depois): mesmo reply, mesma consulta CNPJ, caminhos diferentes.
- Tabela das conversas do mesmo perfil lidas no log da Ultimate em 27/11 e 30/11: todas normais até 10:19 de 30/11 e todas desviadas a partir de 10:58.
- Correção proposta e hipóteses descartadas (plano, BSUID, cadastro, falha pontual).

## Conclusão

A regra adicionada ao `Wpp Shared | Id Empresa Auth` em 30/11 manda para a ativação todo Básico com `statusJira` nulo, o que inclui empresas migradas. A versão anterior não fazia isso: na conversa de 25/11, o mesmo reply levou o mesmo cliente, com os mesmos dados, ao Journey router.

## Quando atualizar

Quando a regra for corrigida no bot (marcar como resolvido e citar a ACR) ou se surgirem outros PRCs do mesmo problema.

## Relacionadas

- [[PRD-181977 - Cliente Básico ativo recebe número não cadastrado no WhatsApp (sem Jira de abertura finalizado)]]
- [[alerta-barrado-whatsapp]]
- [[sunshine-identificar-cliente]]
