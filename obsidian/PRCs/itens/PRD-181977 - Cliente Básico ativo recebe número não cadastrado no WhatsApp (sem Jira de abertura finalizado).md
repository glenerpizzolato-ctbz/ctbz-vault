---
name: prc-basico-ativo-numero-nao-cadastrado-sem-jira-abertura
description: "PRC — cliente Básico ativo, com telefone vinculado, recebe do bot main 'O número de telefone que você está usando não está cadastrado na nossa plataforma': desde 2026-11-30 o reply 'Wpp Shared | Id Empresa Auth' manda Básico sem Jira de abertura finalizado (empresa migrada ou aberta fora) para Id Ativacao → OTP"
metadata:
  type: reference
tags:
  - prc
  - whatsapp
  - ultimate
canal:
  - wpp
dominio:
  - atendimento
sistemas:
  - ultimate
  - atendimento-zendesk
  - plataforma-crm-web
acr: "[[PRD-181977]]"
ocorrencias:
  - PRC-156728
  - PRC-157262
  - PRC-157271
qtd_ocorrencias: 3
ultima_ocorrencia: 2026-12-09
conferido_em: 2026-12-09
---

# Cliente Básico ativo recebe "número não cadastrado" no WhatsApp (sem Jira de abertura finalizado)

## Sintoma

O cliente diz que perdeu o acesso ao WhatsApp, embora o número cadastrado esteja certo. Ao mandar mensagem, o bot main responde "O número de telefone que você está usando não está cadastrado na nossa plataforma. Por segurança, solicitamos que siga as orientações abaixo…" (orienta a pedir o cadastro pelo chat). Até poucos dias antes, o mesmo número funcionava. Costuma chegar etiquetado como `eng_canais_plano_sem_whatsapp`, mas não é bloqueio de plano: a mensagem de plano é outra ("Seu plano atual não possui atendimento via WhatsApp").

## Causa

O reply `Wpp Shared | Id Empresa Auth` (`6aabea0ed20cdb130e7e8915`, bot `[prod] ctbz wpp main`) foi editado em 2026-11-30 14:24 UTC. Depois da consulta do CNPJ, para `categoriaPlano` contendo `BASICO`, ele só segue o fluxo normal se `jiraFinalizado == true` ou `statusJira` estiver em `Finalizado`. Senão, vai para `Pointer | Id Ativacao` (cliente tratado como em abertura) → `Cliente Inativo` → `OTP` → mensagem de "não cadastrado".

A empresa migrada, ou aberta fora da Contabilizei, não tem processo de abertura: a consulta devolve `jiraFinalizado: false`, `statusJira: null`, `aberturaEmpresa: false` e cai na ativação, mesmo com `possuiTelefoneVinculadoEmpresa: true` e empresa ativa. Motivação provável da regra: a mesma do alerta [[alerta-barrado-whatsapp]] (Básico com abertura em andamento precisa ir para a ativação).

## Como confirmar

1. Hoje o telefone autentica: skill `find-company-whatsapp-auth` (`autenticar <tel> --area CRM` → `AUTENTICADO_VERIFICADO`, `BASICO`, 1 empresa).
2. Dashboard da Ultimate, bot main, *Registros de conversas*: filtrar pelo texto de uma mensagem do cliente e abrir a conversa. Pela rota `conversation-log/read-by-conversation-id` (POST `{botId, conversationId}`, a mesma da tela, só leitura), conferir:
    - integração "consulta CNPJ" com `possuiTelefoneVinculadoEmpresa: true`, `categoriaPlano: BASICO`, `jiraFinalizado: false`, `statusJira: null`;
    - a sequência de replies `Id Empresa Auth` → `Id Ativacao` → `Cliente Inativo` → `OTP`.
3. Nos logs do gateway (`atendimento-api-gateway-prd`, projeto `contabilizei-crm`), a trilha do bot é `buscar-por-telefone` → `dados-cliente/experts/cnpj/<cnpj>` (empresa achada) → `identificacao/processos/contagem/<tel>` → `identificacao-cliente/otp/habilitado`.

## Prova de que foi a edição de 30/11

- Conversa de 25/11 do mesmo cliente (Ultimate `b393740b-bbd2-46e5-8185-d30ebc7894ce`): **mesmo reply** `6aabea0ed20cdb130e7e8915`, mesma consulta CNPJ (`jiraFinalizado: false`, `statusJira: null`), e o bot foi das flags para o `Journey router` → AIDA Geral, sem passar por `Id Ativacao`.
- Leitura conversa a conversa no log da Ultimate (perfil: telefone vinculado, empresa ativa, Básico, `statusJira` nulo): em 27/11 (9h às 13h), 7 de 7 seguiram o fluxo normal; em 30/11 até 10:19 BRT, 7 de 7 normais; a partir de 10:58 BRT, 6 de 6 foram para `Id Ativacao`. A mudança entrou entre 10:19 e 10:58 de 30/11; o `lastEdit` das 11:24 é um salvamento posterior da mesma manhã.
- A proporção OTP/início de conversa por hora **não serve como prova sozinha**: numa segunda normal (23/11) ela oscila entre 2% e 4%.
- O reply guarda só o `lastEdit` (sem histórico nem rascunho), e o *Registro de alterações* da Ultimate só mostra mudanças no nível do agente. A versão anterior não pode ser lida, só inferida pelo comportamento. Segundo o time, a edição foi do Rafael Maestro.
- Para achar uma conversa antiga pelo id do Sunshine: `POST conversation/getConversations` com `{startDate, endDate, botId, channel: "chat", limit: 100, skip}`, paginando e filtrando por `platformConversationId`.

Artefato com o BPMN: [[prc-156728-basico-sem-jira-abertura]].

## ACR e defeito

- ACR [[PRD-181977]] (concluída em 2026-12-09: origem Defeito, falha de codificação, item novo, não crítica), com o PRC-156728 vinculado (`is caused by`).
- Defeito [[PRD-181978]] concluído em 2026-12-09: reply `Id Empresa Auth v03` (`6b19ac5cb18424847d126fd7`) faz Básico com `ramosAtividade` contendo `COMERCIO` pular a validação do Jira de abertura e ir para o Journey router. **Básico só de serviço e sem Jira continua indo para Id Ativacao → OTP → "número não cadastrado"** (a regra de abertura em andamento não foi aplicada): se aparecer PRC assim, é o caso remanescente.
- PRC-156728 fechado (`Solved`, devido, bug, Atendimento - WhatsApp) em 2026-12-09.
- Para outros PRCs do mesmo problema: vincular à ACR PRD-181977 e responder depois do fix.
- PRC-157262 (Básico serviço + comércio, aberto em 09/12 à noite): tentativas no bot em 08/12 16:23–16:27 BRT, antes do fix; a cliente tem `COMERCIO`, então o fix já a cobre. Chamado aberto depois do fix com tentativa antiga: conferir a data da tentativa no log do gateway antes de tratar como caso remanescente.
- PRC-157271 (Básico serviço + comércio, aberto em 10/12): tentativas no bot de 04/12 a 09/12 11:19 BRT, todas antes do fix (v03 no ar às 17:01 BRT de 09/12); print de 07/12 13:07. Coberto pelo fix, mesmo tratamento do PRC-157262. Fechado `Solved` em 2026-12-11 (mesmos campos do PRC-157262: devido, bug, Subir código, ofensor `ultimate`).
- O telefone costuma estar só no print (e-mail da cliente à Ouvidoria): baixar o anexo (`downloadJiraIssueAttachment`) e ler a imagem. Os logs do gateway filtram bem por `httpRequest.requestUrl:"<cnpj>" AND httpRequest.requestUrl:"bots"` (o telefone aparece em `contagem/+55<tel>`).

## Campos da consulta CNPJ para a regra de Básico

A integração *consulta CNPJ* do bot chama o crm-web `GET auth/atendimento/v2/bots/whatsapp/dados-cliente/experts/cnpj/{cnpj}` (`BuscarDadosClienteWhatsappExpertsPorCnpjFacade` → `DadosRetornoDTO`). Para "Básico + comércio":

- `empresaLogada.ramosAtividade`: lista de strings (`["SERVICO","COMERCIO"]`).
- `empresaLogada.categoriaPlano` (`BASICO`) e `empresaLogada.possuiAutopilot`.
- `possuiAcessoBasicoPadraoMultibeneficios` (raiz): já calculado; para Básico é `possuiAutopilot || ramosAtividade contém COMERCIO` (e status válido), a mesma regra do `CRM` no atendimento-zendesk.
- Abertura: `empresaLogada.abertura`, `empresaLogada.jiraFinalizado`, `empresaLogada.jiraStatus` (no bot, as variáveis `aberturaEmpresa`, `jiraFinalizado`, `statusJira`).

## Como resolver

Não há ajuste manual por cliente: a correção é no bot. Pedir a quem mantém o fluxo que só mande para `Id Ativacao` quando houver abertura **em andamento** (`aberturaEmpresa: true`, ou `statusJira` não nulo e diferente de finalizado), e não quando `statusJira` for nulo. Depois da correção, pedir ao cliente que chame de novo e fechar o PRC na ACR.

Impacto estimado: as chamadas de OTP do bot nos dias úteis passaram de cerca de 270/dia (23 a 27/11) para cerca de 360/dia (30/11 a 08/12).

## Observação: BSUID

Na mesma conversa, o client WhatsApp já chegava com BSUID (`BR.…`). Isso **não** causou o problema: o `Init session` resolve o telefone (`telefone`, `childBsuid`, `externalIdSunco` separados). Ver [[sunshine-identificar-cliente]].
