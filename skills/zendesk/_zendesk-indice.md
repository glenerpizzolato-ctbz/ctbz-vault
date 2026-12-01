# Zendesk

Skills que leem ou escrevem no Zendesk da CTBZ (`contabilizei.zendesk.com`) pela API REST, com as credenciais da coleção Bruno `~/repositories/experts-bruno/zendesk-api`. Uma seção por contexto (a sub-pasta, que também é o prefixo do nome da skill) e uma linha por skill, com os assuntos que ela cobre.

## Análises (`analyses/`)

- [analyze-csat-overflow](analyses/analyze-csat-overflow/SKILL.md) — para N tickets, diz por que o CSAT Transbordo segurou ou não a pesquisa: checklist das regras (passou/bloqueou), causa concreta e planilha CSV com causa descoberta sim/não; cobre experts-service (legado) e survey-service, por logs e bancos de prd só leitura
- [analyze-ultimate-errors](analyses/analyze-ultimate-errors/SKILL.md) — mapeia as conversas de WhatsApp que caíram em erro nos bots da Ultimate (Technical Error / Action Failed) num período, cruzando o `ultimateai-webhook` com o Sunshine; CSV por bot com cenário, versão da mensagem de erro e identificação do cliente (telefone, CNPJ, ticket, sunshineUserId, BSUID)

## Consultas (`queries/`)

- [find-zendesk-group](queries/find-zendesk-group/SKILL.md) — descobre o nome (e membros) de um grupo do Zendesk de prd pelo id, ou o id pelo nome, só leitura
- [find-zendesk-trigger](queries/find-zendesk-trigger/SKILL.md) — detalha um gatilho (trigger) por id, link do admin ou nome: condições e ações com ids de grupo, usuário, campo, formulário e webhook traduzidos; só leitura, sandbox por padrão e prod só com aprovação

## Operações (`ops/`)

- [clean-zendesk-test-tickets](ops/clean-zendesk-test-tickets/SKILL.md) — lista e fecha (`closed`) os tickets abertos em prd do usuário de teste do Glener (end-user `21878313229212`), que os testes dos bots de WhatsApp deixam nas filas
