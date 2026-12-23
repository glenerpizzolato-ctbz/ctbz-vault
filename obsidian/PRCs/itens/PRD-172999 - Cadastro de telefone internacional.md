---
name: prc-cadastro-telefone-internacional
description: PRC — cliente que mora fora do Brasil pede o cadastro de um telefone internacional (DDI diferente de +55); como resolver, ACR (Rotina PRD-172999) e campos para fechar
metadata:
  type: reference
tags:
  - prc
canal:
  - wpp
dominio:
  - atendimento
  - plataforma
sistemas:
  - atendimento-canais-admin
  - atendimento-zendesk
acr:
  - PRD-172999
ocorrencias:
  - PRC-153094
  - PRC-153204
  - PRC-154248
  - PRC-155742
  - PRC-157080
  - PRC-158410
qtd_ocorrencias: 6
ultima_ocorrencia: 2026-12-22
comandos:
  - ~/ctbz-vault/skills/whatsapp/create-international-phone/scripts/telefone_internacional.py
---

# Cadastro de telefone internacional

## Sintoma

- Cliente reside no exterior e pede para cadastrar um número internacional (ex: +39 Itália, +34 Espanha, +49 Alemanha). Às vezes vem escrito como "trocar o telefone" (PRC-157080): a solução é a mesma, o cadastro internacional é aditivo. A stack modela telefone como brasileiro (ver ACR arquivada PRD-162752, "Domínio telefone modelado como Brasil em toda a stack"), então o cadastro não é feito pela plataforma.

## Como resolver

O Claude faz tudo, sem front admin, print nem uma pessoa, com a skill `create-international-phone` (a mesma API do `atendimento-zendesk` que a tela chama):

1. **Tirar do chamado** o CNPJ e o telefone, em `+<DDI><número>`. Se o DDI, o número ou o CNPJ estiver ambíguo, não supor: o passo vira de uma pessoa.
2. **Cadastrar:**

```bash
~/ctbz-vault/skills/whatsapp/create-international-phone/scripts/telefone_internacional.py <cnpj> '+<DDI><número>'
```

3. **Conferir a saída:** `status` tem de ser `cadastrado` ou `ja_cadastrado`, com o número em `telefones`. É a evidência, no lugar do print. Qualquer outra coisa: parar, sem comentar nem fechar.
4. **Vincular, comentar** ("Telefone adicionado", com o número e o CNPJ) **e fechar**, como abaixo.

O comando está em `comandos` no front-matter desta nota: é isso que autoriza a execução de PRCs do BahCode a rodá-lo sozinha, gravando em prd. Tirar a linha volta a exigir uma pessoa. Numa conversa, o Claude mostra o CNPJ e o número e espera o "sim".

Se falhar:

- **HTTP 400:** número brasileiro ou inválido (a mensagem diz qual). O serviço tira o `0` do prefixo nacional sozinho (ex: `+610466372466` vira `+61466372466`).
- **HTTP 401/403:** chave de prd do `.env` do `atendimento-canais-admin` desatualizada. O `kong_token` do env `prod` da collection do `atendimento-zendesk` também está (401).
- **Desfazer:** `DELETE …/tel-internacional/empresa/<cnpj>` com body `{"telefone"}`. **Nunca** o `DELETE` sem CNPJ: ele remove o número de todas as empresas.
- **API fora do ar:** a tela usa a mesma API, então não ajuda. `INSERT` em `flags_telefone_internacional` é o último recurso: pula a validação e exige transação e aprovação da query.

## ACR para vincular

[PRD-172999](https://contabilizeicontabilidade.atlassian.net/browse/PRD-172999) — Cadastro telefone internacional (tipo Rotina, fica aberta acumulando os PRCs; não encerrar).

## Como vincular e fechar o PRC

- Link `Problem/Incident` no `createJiraIssueLink`: `inwardIssue` = PRD-172999, `outwardIssue` = PRC (o PRC **is caused by** a ACR).
- Em `Backlog` ou `To-do`, o `Solved` não aparece: passar antes por `Em Andamento` (231, de `Backlog`) ou `Started` (61, de `To-do`); depois `Solved` é o 121. O `assignee` não está na tela do `Solved` (400 se for enviado junto): atribuir antes com `editJiraIssue`, se precisar.
- Transição `Solved` (→ Concluído) com os campos usados nos PRCs anteriores (PRC-153094/153204):
  - Classificação do chamado (N3) (`customfield_18430`): Expert - Projetos (`31450`)
  - Devido ou Indevido? (`customfield_19805`): Devido (`22182`)
  - Funcionalidade (`customfield_18681`): Atendimento - WhatsApp (`28568`)
  - Grau do Impacto (`customfield_19493`): Altíssimo - Impactou Cliente (`20698`)
  - Ofensor do Chamado (`customfield_21097`, labels): `telefone_internacional`
  - Resolução do chamado (`customfield_18429`): Resolvido diretamente pela plataforma (`17922`)
  - Tipo de chamado (`customfield_18460`): Suporte a operação (`18048`)
