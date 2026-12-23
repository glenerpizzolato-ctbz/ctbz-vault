---
name: avisos-chatbot-bots-api
description: "Mensagens de aviso do bot de WhatsApp (Avisos do Chatbot): tabela warning_messages e rotas do bots-api, tela do experts-admin e onde a Ultimate as exibe (só no Menu Inic Experts); a checagem aceita plano (bp/experts) a partir do MR !172"
metadata:
  type: reference
tags:
  - bots-api
  - experts-admin
  - ultimate
  - avisos-chatbot
---

# Avisos do Chatbot (warning messages)

Não confundir com o app de Avisos e Mensagens do Zendesk (`zendeskapp-warnings-and-messages`, para atendentes no ticket): este é o aviso mostrado ao **cliente** no bot de WhatsApp.

- **bots-api** `src/domain/ultimateai/warning-messages/`: tabela `warning_messages` (id, created_at, starting_at, ending_at, message; migration `0018`), CRUD em `/ultimate-ai/v1/warning-messages` e `GET …/check-warning-message` → `{hasWarningMessage, message}` com a mensagem ativa mais recente. Cache diário `warning_message:AAAA-MM-DD` (1h), invalidado em create/update/delete. Janelas não podem se sobrepor (409, PRD-157805). As mesmas rotas existem sob `/bff` com Keycloak para o admin. Bruno em `docs/bruno/ultimate-ai/warning-messages/`.
- **experts-admin** `src/modules/AvisosChatbot/`: tela de cadastro (lista com ativas/agendadas/expiradas, formulário de janela + texto de até 500 caracteres) via `/api/bots-api/…` → `/bff/…`.
- **Ultimate**: o bot main só chama a checagem dentro do `Wpp Exp | Menu Inic v56`, depois de carteira e horário comercial. BP (que o Journey router manda direto para a AIDA) nunca vê aviso. A checagem não recebe dado do cliente: quem define o público é a posição do nó.
- **Plano (MR !172, 18/12/2026, draft)**: coluna `plan` (enum `warning_messages_plans`: `ALL | BP | EXPERTS`, default `EXPERTS` pela migration `0025`, para aviso criado sem plano não chegar ao BP; as linhas antigas viraram `EXPERTS` na `0024`). O check aceita `?bp=true` / `?experts=true` (vale `ALL` + o plano pedido); sem nenhum dos dois, ALL mais EXPERTS (chamada do Menu Inic). O 409 só ocorre se os planos se cruzam (BP e EXPERTS coexistem; ALL conflita com todos). Cache antigo sem `plan` falha no parse e cai no banco. Nomes do schema em inglês, a pedido do usuário. Tela no experts-admin: MR !17 (campo `plan`). MR: https://gitlab.com/ctbz/experts/atendimento-canais/bots-api/-/merge_requests/172 (em dev desde 18/12/2026; E2E com 23/23 em 21/12/2026, PRD-183808, ver [[testar-e2e-em-dev]])
- Plano para levar o aviso para antes do Journey router com público por plano (18/12/2026): artefato [[avisos-antes-do-router]].
- **Em andamento (PRD-183805, 18/12/2026)**: bots-api !172 (sub-task PRD-183806) e experts-admin !17 (PRD-183807), ambos em draft. Contrato final: coluna `plan` (enum `warning_messages_plans`: `ALL | BP | EXPERTS`, default `EXPERTS`; existentes viram `EXPERTS`), checagem com `bp`/`experts` (`z.stringbool`); **sem parâmetros vale `ALL` + `EXPERTS`** (a chamada atual do Menu Inic não vê aviso só de BP). 409 só quando os planos se cruzam. No admin, o campo aparece como "Público" (Todos/BP/Experts), obrigatório. Deploy: !172 antes do !17, depois a Ultimate.

## Armadilha: WAF da Azion no admin de prod (21/12/2026)

- Em prod, o `admin.ctbz.com.br` passa pela Azion. Colchetes `[ ]` e parênteses `( )` no campo `message` eram lidos como XSS pelo WAF, e o POST voltava **400 com a página "Azion - Default error page"** ("Status Code 0": não chega ao bots-api). O axios mostra só "Request failed with status code 400". Para diagnosticar, ler o corpo HTML da resposta (Request ID, edge, IP) e mandar para SecOps.
- SecOps liberou o POST da rota tirando o `message` da inspeção. O **PUT** (`/warning-messages/{id}`) ainda não estava coberto em 21/12: edição com colchete ou parêntese pode dar 400.
- Como a borda deixou de proteger o campo, SecOps pediu no bots-api: papel de admin no POST, PUT e DELETE do BFF (hoje vale qualquer token Keycloak com audiência `experts-service`; o BFF de business-hours tem o mesmo padrão), validação do `message` no zod (tamanho, sem `<`, `>` ou caracteres de controle, talvez sem URL) e `created_by`/`updated_by`.
- E2E da tela em prod: 10/10 em 21/12/2026 (PRD-183808, comentário com GIF e prints). Avisos de teste numa janela futura e apagados no fim. URL: `https://admin.ctbz.com.br/experts/#/avisos-chatbot` (o `admin.contabilizei.com` dá Not Found).

## Virada na Ultimate em prd (21/12/2026): `{{warningMessage}}` cru

- A checagem com `bp`/`experts` (nó novo antes do Journey router) aparece nos logs do bots-api em prd desde **13:37:57 UTC de 21/12**. O Menu Inic continua chamando sem parâmetros (7 de 39 conversas entre 13:39 e 13:44), então o Experts passa pela checagem duas vezes.
- No teste com o aviso id 5 (criado às 13:39:51 e apagado às 13:44:22 UTC), o bot mostrou o texto `{{warningMessage}}` em vez do aviso. A API respondeu 200 em todas as chamadas, com o contrato de sempre (`{hasWarningMessage, message}`). Hipótese principal: a integração nova do router não mapeia `message` para o parâmetro `warningMessage`, que hoje só é preenchido pela integração do Menu Inic. A Ultimate deixa variável não preenchida como texto literal (o mesmo acontece com o header `x-atendimento-id: {{x-atendimento-id}}` nos logs).
- Para investigar por conversa: Cloud Logging do bots-api (`contabilizei-prod-01`, namespace `atendimento-canais-prd`, `httpRequest.requestUrl:"check-warning-message"`); o `jsonPayload.traces.x-conversation-id` é o id da conversa no Sunshine. O corpo da resposta não é logado.

## Tela no admin de canais e autor do aviso (22/12/2026, MRs em draft)

- **bots-api** [!180](https://gitlab.com/ctbz/experts/atendimento-canais/bots-api/-/merge_requests/180) `feat/warning-messages-autor`: `message` até 500 caracteres, sem `<`, `>` nem caracteres de controle (só a quebra de linha passa; link é aceito); colunas `created_by`/`updated_by` (migration `0027`). O autor vem do header `x-actor` na rota de serviço (sem ele, 400) e do token no `/bff`, onde o header é ignorado.
- **kong-config** [!793](https://gitlab.com/ctbz/devops/recursos/kong-config/-/merge_requests/793) `feat/bots-api-avisos`: rotas `avisos-leitura` (GET) e `avisos-escrita` (POST, PUT, DELETE), grupos `bots-api-avisos-leitura`/`-escrita`, dados ao `atendimento-canais-admin-to-bots-api` e ao `bruno-experts-to-bots-api`.
- **atendimento-canais-admin** [!301](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/301) `feat/whatsapp-mensagens-de-aviso`: tela `/notificacoes/whatsapp/avisos`, chaves `notificacoes.whatsapp.avisos` e `.editar`, domínio de auditoria `avisos-whatsapp`.
- **Deploy**: bots-api, kong-config, admin, liberar acessos e só então remover a tela do `experts-admin` e o `WarningMessagesBFF` (é o que fecha a escrita sem papel).
- **Teste local sem dev**: subir só o DAO e o router num script **CommonJS** (`.ts` com `main()`); em `.mts` o módulo carrega duas vezes, o `instanceof WarningMessageTimeConflictError` falha e o 409 vira 500. Num banco vazio, aplicar só as migrations que citam `warning_messages`: rodar todas juntas quebra no enum `TRIAL` de `schedule_flow`.
- **Remoção no experts-admin** (PRD-184180, 22/12/2026): MR [!18](https://gitlab.com/ctbz/experts/frontend/experts-admin/-/merge_requests/18), branch `feat/PRD-184180`. Só mergear depois do kong-config !793 em prd, da tela nova validada e dos acessos liberados. O link antigo `/avisos-chatbot` redireciona para a tela nova; `src/shared/ds/` e `@fontsource/inter` saem junto. Remover a tela não fecha a escrita sem papel: isso só acontece ao tirar o `WarningMessagesBFF` do bots-api.
- **Teste local de ponta a ponta (22/12/2026, 50/50)**: evidências na sub-task PRD-184181 e em `~/Downloads/tests/e2e-PRD-184181/` (`run.py` é o roteiro do Playwright, `kc.cjs` o Keycloak falso). Para vários perfis num admin só: subir o `vite dev` com `KEYCLOAK_URL` apontando para um JWKS local e `GCLOUD_PROJECT` diferente de `atendimento-canais-dev` (senão o RBAC desliga), e mandar o JWT de cada perfil no header. As concessões e a auditoria gravam no emulador do Firestore, que pede Java 25: usar a imagem Docker `google-cloud-cli:emulators`. Faltam os testes em dev e prd pelo Kong (!793 mergeado em 22/12/2026: aplicado em dev, deploy manual de prd pendente na data).
- **Armadilha do redirecionamento no experts-admin**: guard que chama `location.replace` e devolve `false` não redireciona quem cola o link com o app já aberto (volta ao dashboard), porque o vue-router desfaz o histórico. Corrigido no `avisosChatbotGuard`; o `emissaoMassivaGuard` ainda tem o problema.

## Tela nova não cadastra nem edita em prd: WAF da Azion de novo (23/12/2026)

- **Sintoma:** "O bots-api recusou o aviso. Confira o período, o público e a mensagem." em todo POST e PUT da tela do atendimento-canais-admin; o DELETE funciona.
- **Causa:** o servidor do admin chama `https://api.contabilizei.com.br/bots-api` (`BOTS_API_URL`), que passa pela Azion. O WAF barra `(`, `[` e quebra de linha no `message`. A liberação de 21/12 foi para a rota do admin antigo (`admin.ctbz.com.br`, só POST) e não vale para o host e path novos. A chamada nem chega ao Kong; período e público não têm relação.
- **Agravante:** o `BotsApiClient` do admin guarda só o status e o `RECUSAS[400]` atribui todo 400 ao bots-api, o que esconde a página HTML da Azion.
- **Correção:** SecOps tirar o `message` da inspeção no POST e no PUT de `api.contabilizei.com.br/bots-api/ultimate-ai/v1/warning-messages(/{id})`.
- **Gravar direto no banco** (foi o contorno do dia, aviso 9) não invalida o cache `warning_message:AAAA-MM-DD`: o bot pode levar até 1h para ver a mudança.
- **Liberado em 23/12/2026 às 15:24** (exceção do `message` no POST e no PUT novos). Conferido às 15:53, sem apikey: aviso real, parênteses, colchetes, quebra de linha e link chegam ao Kong (401) nos dois métodos. A exceção do caminho antigo (`/bots-api/bff/...`) será retirada.
