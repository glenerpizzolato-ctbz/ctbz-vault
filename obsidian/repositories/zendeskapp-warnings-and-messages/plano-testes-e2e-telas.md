---
name: zendeskapp-warnings-and-messages-plano-testes-e2e-telas
description: "Plano de testes E2E das telas do app Avisos e Mensagens (PRD-180244): onde roda cada cenário (local com API falsa, testes automatizados, Zendesk de dev, prd só se precisar), pré-requisitos, blocos A-H e as divergências conhecidas antes da execução (Certificadora fora da tela)"
metadata:
  type: project
tags:
  - zendeskapp-warnings-and-messages
  - tests
criado_em: 2026-11-30
---

# Plano de testes E2E das telas

Sub-task de teste: [PRD-180244](https://contabilizeicontabilidade.atlassian.net/browse/PRD-180244), filha do [[PRD-179460]]. O mapa completo, com ID, ambiente, esperado e situação de cada cenário, está na descrição do card. O formato segue o card de testes da API (PRD-180109): evidências num comentário por rodada e um zip anexado no fim.

## Onde roda cada cenário

- **Local (L):** `VITE_MOCK_API=true pnpm dev`, com o papel em `VITE_MOCK_ROLE` (`publicador`, `leitor` ou vazio). A API falsa responde com as mensagens do protótipo e **não simula erro nem lista vazia**.
- **Teste automatizado (T):** os estados difíceis de provocar à mão (erro ao carregar, lista vazia, falha ao salvar, conflito de versão, alcance indisponível) já têm teste de tela no Vitest. A evidência é o nome do teste e a saída.
- **Dev (D):** Zendesk `contabilizei1637606740`, com o app do `deploy-dev` da `master` (ou `pnpm dev:zendesk` com `?zcli_apps=true`) e navegação pelo claude-in-chrome. Os grupos do usuário são trocados pela API do Zendesk com o CSRF da sessão (receita em [[plano-testes-e2e]]).
- **Prd (P):** só se precisar, com um smoke depois do deploy.

## Blocos

A acesso e papéis · B lista · C cadastro e edição · D critérios e valores · E salvar, histórico e concorrência · F ponta a ponta em dev (a mensagem criada pela tela volta na consulta por ticket) · G design system, acessibilidade e fuso · H prd.

## Divergências conhecidas antes da execução

- **Certificadora fora da tela:** o `catalogo.ts` ainda a deixa de fora, mas a API já a entregou no [[PRD-179805]]. Precisa de sub-task de desenvolvimento.
- Destinatários não ordena, CNAE sem descrição, e Natureza jurídica e Cidade digitadas por código: são lacunas da API, ver [[telas-e-design-system]].

Relacionadas: [[plano-testes-e2e]] (base do app, PRD-179547).

## Execução de 30/11/2026

Resultado na descrição e nos comentários da PRD-180244, com o anexo `e2e-PRD-180244.zip` (cópia local em `~/Downloads/tests/e2e-PRD-180244/`). Passaram 55 cenários. Ficaram 4 defeitos:

- **DT1 (front):** processo de 16 dígitos é recusado, porque `catalogo.ts` usa `^\d{1,12}$`.
- **DT2 (front):** o resumo mostra "1 cliente recebem hoje".
- **DT3 (API):** a busca da lista não acha por nome de guardião, de grupo nem pelo rótulo do critério, porque compara com os ids gravados.
- **DT4 (front, alta):** dentro do Zendesk as mensagens de erro da API não chegam à tela. A API responde 400 `valor_invalido` ou 404 `cnpj_nao_encontrado`, mas a tela mostra "Não foi possível conferir agora". Causa provável: o corpo vem em `responseText` e o `corpo()` só lê objeto. Os testes não pegam porque o client falso entrega `responseJSON`.

Também falta a Certificadora na tela (D10).

## Armadilhas de testar o app dentro do Zendesk pelo Chrome

- O app roda num iframe de outro domínio (`1321165.apps.zdusercontent.com`). O `javascript_tool` só alcança a página do Zendesk, e o `find`/`read_page` vê só parte do iframe: botões sim, `<select>` e `input type=file` não. Por isso é preciso operar por coordenadas e teclado.
- **`<select>` nativo:** clicar, digitar o começo da opção e dar Enter. Para opção com acento ("é"), digitar não funciona; usar ↑/↓ e Enter.
- **Upload de planilha:** o `file_upload` não alcança o input dentro do iframe. A planilha fica para o app local (`VITE_MOCK_API`), e a contagem real fica pela API.
- **Rede:** as chamadas do app passam pelo proxy da página principal (`/api/v2/zendesk_apps_proxy/proxy/apps/secure/...`), então o `read_network_requests` mostra o status real de cada rota.
- **Faixa "Sandbox":** no dev, a faixa laranja empurra o iframe ~40 px, e o rodapé fixo (Cancelar/Salvar) só aparece depois de rolar a página do Zendesk.
- **Consulta por ticket pela API com JWT** (harness da [[testes-e2e-avisos-mensagens]]): além de `iss`, `sub` e `exp`, o guard exige as claims `email` e `role`, como o app manda. Sem elas a API responde 403 "Forbidden resource".
- **Ticket para o ponta a ponta:** o `tickets.organization_plano` é o plano da abertura e costuma estar desatualizado. Use um cliente de plano conhecido (ex: 57664833000174, Avançado, ticket 25313). O crm-web de dev dá 502 com frequência; repetir resolve, ou trocar de ticket.
- **Vencida sem esperar o tempo passar:** um UPDATE temporário em `avisos_mensagens` (`status='ATIVA'`, `fim_em=now()-1h`), desfeito no fim. O histórico não muda, como pede o critério de aceite 5 da lista.

## Correções (30/11/2026)

Uma task por defeito no sub-terminal `w42` da feature, sem sub-task do Jira:

| Defeito | MR | Task |
| --- | --- | --- |
| DT4, erros da API no Zendesk | !9 | `1796070122748` |
| DT1, processo de até 19 dígitos | !10 | `1796070123119` |
| DT2, concordância (resumo e planilha) | !11 | `1796070123460` |
| D10, Certificadora (só Certisign, como a API) | !12 | `1796070123784` |
| DT3, busca por nome do guardião, grupo e critério | atendimento-zendesk !273 | `1796070124136` |

Ponto importante do DT4: a causa não era só o `responseText`, mas também o envelope `errors[0].details` da API. Ver [[erros-da-api-no-client-request]].

## Reteste depois das correções (30/11/2026, rodada 4)

Resultado no comentário da PRD-180244. Em dev, depois do deploy dos !9 a !12: DT4, DT1, DT2, D10 e F2 confirmados. O DT3 (busca por nome, atendimento-zendesk !273) está no ar em prd (revision 93, só pods novos), mas **não deu para retestar**: a lista de prd está vazia e o dev desse serviço só recebe a correção pela `develop`. Para fechar, buscar por nome de guardião, de grupo e de critério onde houver mensagens (dev depois do deploy da `develop`, ou prd quando houver cadastro).

**DT5 (novo, front):** o `POST /alcance` devolve `criteriosForaDaBase` e `aproximado` para Processo, Planilha de processo, Ramo, Cidade e Certificadora (sem dado na base do alcance); o total é só um piso e a RN14 fica com o front, mas a tela ignora esses campos e **bloqueia o Salvar** com "Ninguém recebe esta mensagem". Sub-task PRD-180293, task `1796076179311` no `w42`.

Acompanhar o rollout em prd sem VPN: o cluster privado só responde com a VPN e os eventos do Kubernetes não vão para o Cloud Logging, mas os logs dos contêineres vão. Listar os pods que logam (`resource.type="k8s_container"`, `namespace_name="crm-prd"`, `pod_name:"atendimento-zendesk-prd"`) numa janela de 2 a 3 minutos: o rollout acabou quando só o ReplicaSet novo aparece.

## E2E PRD-180326 (01/12/2026): ordenar por Destinatários e listas

Resultado na descrição e nos comentários da [PRD-180326](https://contabilizeicontabilidade.atlassian.net/browse/PRD-180326), com o anexo `e2e-PRD-180326.zip` (cópia local em `~/Downloads/tests/e2e-PRD-180326/`). Os 5 critérios de aceite do PRD-180303 passaram; ficou aberto o **DT1** (D3 do PRD-180109): a natureza jurídica nunca casa na base do alcance, então a tela bloqueia o Salvar de qualquer regra com Natureza jurídica, inclusive ao reeditar as antigas.

- **Abrir o app sem achar o ícone:** `https://contabilizei1637606740.zendesk.com/agent/apps/avisos-e-mensagens` (instalação `32135121817500`; conferir com `GET /api/v2/apps/installations.json` pela sessão da página).
- **Seletores com busca:** o popup fecha ao clicar fora dele; um clique "no campo de busca" depois que ele fechou cai no editor de conteúdo. Abrir o seletor e digitar direto (o foco já vai para a busca).
- **Filtro de UF da Cidade:** é um `<select>` nativo dentro do popup; clicar, digitar a sigla e Enter.

## Alcance desligado (PRD-180966, 04/12/2026)

E2E em dev do MR !30 (parâmetro `alcanceHabilitado`), registrado no comentário da [PRD-180966](https://contabilizeicontabilidade.atlassian.net/browse/PRD-180966), com prints (cópia em `~/Downloads/tests/e2e-PRD-180966/`). Com o alcance desligado: lista e cadastro sem nenhuma chamada a `/alcance`, Destinatários sem número e sem ordenação, cadastro sem selo/resumo/guardiões/"Ninguém recebe", e salvar com um grupo de 0 guardiões grava (RN14 desligada). O cenário ligado não rodou em dev: mudar o parâmetro da instalação pela API do Zendesk (PUT `/api/v2/apps/installations/32135121817500.json` com o CSRF da sessão) foi barrado pelo classificador de permissão do Claude Code; quem testar marca "Mostrar o alcance" à mão em Admin Center > Apps. O deploy-dev grava `alcanceHabilitado: false` na instalação (o template de `environments/` não tem o parâmetro e vale o default).
