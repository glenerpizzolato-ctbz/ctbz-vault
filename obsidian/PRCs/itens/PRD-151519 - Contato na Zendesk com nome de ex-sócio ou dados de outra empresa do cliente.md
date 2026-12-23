---
name: prc-zendesk-contato-ex-socio-outra-empresa
description: PRC — telefone/contato do cliente aparece na Zendesk com o nome de um ex-sócio, ou com e-mails de outra empresa do mesmo cliente; como descobrir tudo sozinho a partir dos CNPJs, nomes e telefones do chamado (Zendesk + plataforma) e montar o plano de antes e depois
metadata:
  type: reference
tags:
  - prc
canal:
  - wpp
  - email
dominio:
  - atendimento
sistemas:
  - zendesk
  - plataforma
  - atendimento-canais-admin
acr:
  - PRD-151519
ocorrencias:
  - PRC-156759
  - PRC-157841
qtd_ocorrencias: 2
ultima_ocorrencia: 2026-12-16
---

# Contato na Zendesk com nome de ex-sócio ou dados de outra empresa do cliente

## Sintoma

- "Atualizar nome do contato no ZD": o cliente escreve pelo telefone dele e é identificado como outra pessoa (geralmente um ex-sócio).
- Costuma vir com "o cliente tem duas empresas conosco, o contato é o mesmo".
- Variações: e-mail de uma empresa preso no usuário da outra, vários usuários da mesma pessoa, telefone do ex-sócio ainda na plataforma.

## Descoberta (fazer antes de falar com o dev)

O chamado já traz CNPJ(s), nomes (cliente atual e, às vezes, o ex-sócio), telefone e e-mail. Com eles, levantar sozinho o retrato completo, só com leitura, e entregar o diagnóstico com o plano pronto. Zendesk pela API de prod da coleção `~/repositories/experts-bruno/zendesk-api` (**só GET**); plataforma pelas skills de empresa.

1. **Organizações**: para cada CNPJ do chamado (e os que aparecerem depois), `GET /api/v2/organizations/search?external_id=<CNPJ>` e `GET /api/v2/organizations/<org_id>/users.json`.
2. **Usuários pelo telefone**: `GET /api/v2/users/search?query=phone:*<8 últimos dígitos>`. Mais de um resultado = duplicado.
3. **Usuários pelos nomes**: `GET /api/v2/users/search?query=name:"<nome do cliente>"` e o mesmo para o nome que aparece no lugar (o ex-sócio, tirado do print ou do usuário achado pelo telefone). Um ex-sócio pode ter um usuário por e-mail.
4. **Identidades de cada usuário achado**: `GET /api/v2/users/<id>/identities.json` (e-mails e telefones), mais `organization_id`, `external_id` e a quantidade de tickets.
5. **E-mail na empresa errada**: comparar o domínio e o usuário do e-mail com a razão social de cada organização (ex: `contato@evoxcon.com.br` e `evox.repesentacoes@outlook.com` são da EVOXLIFE, não da Simplifica). E-mail que remete a uma empresa e está num usuário da outra entra no plano.
6. **Plataforma, empresa a empresa**: `python3 ~/.claude/skills/find-companies-by-phone/scripts/bots_api.py telefone-cnpj <telefone> <CNPJ>` mostra os telefones cadastrados e se o telefone está vinculado; rodar com o telefone do cliente e com o do ex-sócio. A skill `find-companies-by-phone` diz em que empresas cada telefone ainda está. Conferir também o **responsável** (nome e e-mail) de cada empresa: a sincronização da plataforma acha o usuário pelo e-mail do responsável e sobrescreve nome e telefone (ver [[sincronizacao-usuario-zendesk]]).

## Diagnóstico: o que procurar

| Achado | Indício | Vai para o plano |
| --- | --- | --- |
| Usuários duplicados da mesma pessoa na mesma org | mesmo telefone/nome, mesma `organization_id` | mesclar no que tem mais tickets ou o e-mail principal |
| Usuários do ex-sócio na mesma org | nome do ex-sócio, um por e-mail | mesclar num só |
| E-mail na empresa errada | domínio/nome do e-mail remete à outra empresa | tirar do usuário errado e pôr no da empresa certa |
| Telefone do cliente no usuário do ex-sócio | identidade `phone_number` | remover de lá |
| Nome do ex-sócio no usuário que fica | `name` | renomear para o cliente atual |
| Telefone do ex-sócio na plataforma | lista de telefones da empresa | trocar pelo do cliente (senão a sincronização volta o nome) |
| Responsável errado na plataforma | responsável = ex-sócio | indevido para nós: troca de responsável é de Onboarding e Retenção ([[Indevido - Troca do responsável da empresa (Onboarding e Retenção)]]) |

Não mesclar usuários de organizações diferentes: cada empresa mantém o seu usuário, mesmo que seja a mesma pessoa.

## Plano (formato antes e depois)

Propor o plano em passos numerados, cada um com o antes e o depois, nesta ordem (mesclar primeiro, depois mover e-mails, depois renomear, por último a plataforma):

1. Mesclar os usuários duplicados do cliente em cada empresa.
2. Mesclar os usuários do ex-sócio da mesma empresa.
3. Remover dos usuários da empresa A os e-mails que são da empresa B.
4. Adicionar esses e-mails no usuário do cliente na empresa B.
5. Remover o telefone do ex-sócio do usuário que fica.
6. Renomear o usuário que fica para o nome do cliente.
7. Na plataforma, trocar o telefone do ex-sócio pelo do cliente na lista de telefones da empresa.

Armadilhas na execução:

- Merge com `external_id` no duplicado volta 422 em prod: limpar o `external_id` e mesclar de novo ([[sustentacao-zendesk-merge-usuarios]]).
- Um e-mail só pode estar num usuário da Zendesk: remover a identidade de um antes de adicionar no outro (ou mesclar, que leva a identidade junto).
- Se o responsável da plataforma tiver o e-mail de um usuário corrigido, a próxima sincronização renomeia esse usuário: conferir antes de fechar.

### Exemplo: PRC-156759 (EVOXLIFE 58477354000101 e Simplifica 57017690000109, cliente GLAUCO CANDIDO DE ALMEIDA, ex-sócia LEILA FENIAR)

Retrato achado: 2 usuários do Glauco na EVOXLIFE (um com `glauco08@gmail.com` e o telefone, outro só com o telefone); 3 usuários "LEILA FENIAR" (`contato@simplificaconsorcio.com.br`, `contato@evoxcon.com.br`, `evox.repesentacoes@outlook.com`); usuário da Simplifica com o telefone do Glauco e o da Leila; telefone da Leila na lista de telefones da Simplifica na plataforma.

1. Mesclar os 2 usuários do Glauco da EVOXLIFE (mesmo telefone e empresa).
2. Mesclar os usuários da Leila da Simplifica.
3. Remover dos usuários da Leila os e-mails da EVOX (`contato@evoxcon.com.br`, `evox.repesentacoes@outlook.com`).
4. Adicionar esses e-mails no usuário do Glauco da EVOXLIFE.
5. Remover o telefone da Leila do usuário da Simplifica.
6. Renomear o usuário da Simplifica (Leila) para GLAUCO CANDIDO DE ALMEIDA.
7. Na plataforma da Simplifica, trocar o telefone da Leila pelo do Glauco (`(11) 98793-5000`).

### Variação: atendido como a empresa baixada do outro sócio (PRC-157841, em aberto)

O cliente diz que "o WhatsApp não responde" ou que "esse não é meu CNPJ". O bot acha o CNPJ certo pelo telefone (plataforma), mas o ticket nasce no contato dono da identidade `messaging`/`phone_number` e herda a organização dele (`plano:básico`, `status:inativo`). O ticket fica com duas tags `cnpj:` diferentes, que é o indício mais rápido, e o atendimento em BP responde pela empresa baixada. Conferir as identidades, não só o campo `phone` do contato: mudar o telefone do contato certo não move a identidade de WhatsApp.

## ACR para vincular

[PRD-151519](https://contabilizeicontabilidade.atlassian.net/browse/PRD-151519) — Desincronização de Dados de Contato.

## Como fechar o PRC

- Comentário para o relator (mencionando-o) com "o que encontramos" e "o que foi feito", e os prints de antes e depois no meio do texto (upload pelo `uploadAttachmentToJiraIssue` fase 1 e `<figure>` no comentário em HTML; um token de upload serve para vários arquivos da mesma coleção).
- Link `Problem/Incident`: `inwardIssue` = PRD-151519, `outwardIssue` = PRC.
- `Solved` (121) com os campos de [[PRD-151519 - Cliente com mais de um contato cadastrado com mesmo telefone na zendesk]], Ofensor `zendesk_dados_desatualizados`.
