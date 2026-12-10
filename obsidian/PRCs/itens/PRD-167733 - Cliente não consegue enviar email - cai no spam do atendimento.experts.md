---
name: prc-email-inbound-spam-atendimento-experts
description: PRC — cliente envia e-mail para atendimento.experts@contabilizei.com.br mas cai no spam (Google) da nossa caixa e nenhum ticket é criado; quem abriu a PRC resgata pelo formulário de resgate do spam (Apps Script) e a PRC fecha na ACR PRD-167733 com mensagem padrão
metadata:
  type: reference
tags:
  - prc
canal:
  - email
dominio:
  - atendimento
sistemas:
  - google-workspace
  - zendesk
acr:
  - "[[PRD-167733]]"
ocorrencias:
  - PRC-148705
  - PRC-152490
  - PRC-152605
  - PRC-153076
  - PRC-153105
  - PRC-154406
  - PRC-155848
  - PRC-156271
  - PRC-156338
  - PRC-156498
  - PRC-156514
qtd_ocorrencias: 11
ultima_ocorrencia: 2026-12-01
---

# Cliente não consegue enviar email — cai no spam do atendimento.experts

> [!info] Diferença para o caso parecido
> Aqui o cliente **de fato envia** e a mensagem chega até nós, mas cai no
> **nosso** spam. Se o cliente recebeu bounce `5.7.520 AS(4810)`, o bloqueio é
> no provedor dele. Veja
> [[PRD-168171 - Cliente não consegue enviar email - bloqueio de spam no provedor do cliente]].

## Sintoma

- O cliente envia para `atendimento.experts@contabilizei.com.br` e nenhum
  ticket é criado. **Não há bounce.**
- Às vezes outros endereços do mesmo cliente funcionam normalmente.
- **Quando há evidência de que o cliente enviou para esse e-mail, geralmente é
  este o problema.**

## Causa

- A mensagem cai no **spam do Google** da conta `atendimento.experts`, e por
  isso não vira ticket no Zendesk.
- Pode estar ligada à reputação ou à segurança (SPF/DKIM/DMARC) do domínio do
  remetente. Exemplo: o domínio `pm.me` (ProtonMail) foi retido em "Tickets
  Suspensos" / rejeitado de forma silenciosa.

## Como confirmar

> [!tip] Triagem pelos prints da PRC
> Se o print do cliente mostra o e-mail **na caixa de enviados**, endereçado a `atendimento.experts@` (às vezes aparece só como "Support" ou "Equipe Contabilizei Experts"), **sem NDR**, e o remetente é Gmail ou Google Workspace (a interface do Gmail mostra "enviado por <domínio>"), é este caso, não o do provedor do cliente. Anexos `.zip`/PDF aparecem com frequência nesses casos. Lote de out/2026: PRC-152490 (722.network, `.zip`), PRC-152605 (smartflowsistemas.com.br, PDF, recorrente), PRC-153076, PRC-153105 (gmail.com).

> [!tip] Variações vistas no PRC-154406 (CC Iglesias, nov/2026)
> O remetente pode enviar por um serviço como a Brevo (SPF/DKIM/DMARC ok, aceito pelo Google com 250) e a resposta a um ticket pode ir direto para `support+id…@contabilizei.zendesk.com` em vez de `atendimento.experts@`. Nesse caso a mensagem pode ficar nos *Suspended Tickets* do Zendesk, não no spam do Google: olhar os dois.
> Desfecho em dez/2026: nada no spam nem depois de um novo envio do cliente (02/12), e a resposta direto para `support+id…@contabilizei.zendesk.com` (que não passa pelo Google) também sumiu, o que aponta para os *Suspended Tickets* / lista de bloqueios do Zendesk. Os tickets do cliente no banco (`prd_crm_atendimento_zendesk`, tabela `tickets`) eram todos via Formulário web. Quando o resgate não acha nada, ir direto aos *Suspended Tickets* e, para o Google, ao Email Log Search do admin.
> Em 10/12 rodamos nós mesmos o formulário para os dois remetentes (nada no spam, com o envio de 02/12 dentro dos 30 dias) e conferimos os usuários pela API do Zendesk com a sessão do navegador (`/api/v2/users/search.json?query=<email>`, `/api/v2/users/<id>/identities.json`, `/api/v2/organizations/<id>/users.json`): todos ativos, não suspensos e na org certa, então não era usuário. A API de `suspended_tickets` volta **403** para a nossa conta: os suspensos só com admin do Zendesk.

- Verificar a caixa de spam de `atendimento.experts@` na janela do envio.
- Verificar os *suspended tickets* e a *blocklist* do Zendesk.

## O que fazer

O resgate é **autoatendimento**: quem abriu a PRC usa o formulário de resgate (Apps Script) para tirar o e-mail do spam. Nós só fechamos a PRC atrelada à ACR padrão e respondemos com a mensagem padrão abaixo, marcando quem abriu.

- **Link para o comentário (usar só este, desde dez/2026):** https://sites.google.com/contabilizei.com.br/resgate-emails-spam
- **Outros acessos (não colocar no comentário):**
  - Site novo: https://sites.google.com/contabilizei.com.br/resgate-spam-experts
  - Formulário direto (script): https://script.google.com/a/macros/contabilizei.com.br/s/AKfycbzaeSzfRGUefwIYNCu1tGlt9c2QzVk1amhSl6wA9B0s9Y-dLh-ejoj-8fckfRF0nLdx/exec
- **Como funciona (tela "Resgate de e-mails do spam"):** informa-se o **e-mail do cliente** (remetente) e clica-se em **Resgatar e-mail**. O script procura no spam de `atendimento.experts@` a mensagem **mais recente** desse remetente; se achar, tira a conversa do spam e devolve à caixa de entrada (vira ticket no Zendesk) e encaminha uma cópia para o e-mail corporativo de quem executou. Se não houver e-mail do cliente no spam, nada muda. **Só encontra e-mails que caíram no spam nos últimos 30 dias**: depois disso o Google apaga a mensagem do spam e não há mais o que resgatar (nesse caso, o cliente precisa reenviar). Com mais de uma mensagem do mesmo cliente no spam, rodar de novo para cada uma. A cópia encaminhada pode cair no spam de quem executou. Todas as consultas ficam registradas. Acesso só com conta `@contabilizei.com.br`.
- **Log das execuções:** cada uso do formulário vira uma linha na planilha [Log - resgate de spam](https://docs.google.com/spreadsheets/d/17FYIwzGmvW9kdelaknkLlT9uSYRoRCMZYz1i5nEYMEw/edit?gid=0#gid=0) (aba `Página1`), com as colunas `Data`, `Remetente` (e-mail do cliente informado), `Destino` (caixa onde se procurou), `Assunto` (da mensagem resgatada) e `Resultado` (`OK` quando resgatou, `nenhum e-mail no spam` quando não achou). Serve para conferir se quem abriu a PRC já rodou o resgate e qual foi o resultado antes de responder ou fechar (dá para ler pelo MCP do Google Sheets, `get_values` com o id da planilha). O `Destino` nem sempre é `atendimento.experts@`: já aparece caixa de pessoa (ex: teste em 18/11/2026), então o script aceita outras caixas.

### Passo a passo da PRC

1. Conferir a data do envio do cliente: se passou de 30 dias, o resgate não vai achar a mensagem, então já orientar o **reenvio** pelo cliente e o resgate em seguida (ver "Resposta quando o resgate não encontra o e-mail").
2. Confirmar pelo sintoma/prints que é este caso (envio para `atendimento.experts@`, sem bounce). Se houver NDR `5.7.520 AS(4810)`, é o caso do provedor do cliente, não este.
3. Atribuir a PRC ao Glener (regra de `_prcs-indice`).
4. Comentar a **mensagem padrão** abaixo, com **mention do reporter da PRC** (quem abriu o chamado) e o e-mail remetente do cliente preenchido.
5. Vincular à ACR padrão [PRD-167733](https://contabilizeicontabilidade.atlassian.net/browse/PRD-167733): link `Problem/Incident` no `createJiraIssueLink`, `inwardIssue` = PRD-167733, `outwardIssue` = PRC (a PRC **is caused by** a ACR).
6. Fechar: de `To-do`, `Started` (61, → Em Andamento); de `Backlog`, `Em Andamento` (231). Depois `Solved` (121, → Concluído), com os 7 campos obrigatórios. Valores usados de fato nos PRCs fechados por este fluxo (PRC-152490, 152605, 153076, 153105, 155848):
   - Classificação do chamado (N3) `customfield_18430` = Experts - CRM (`39474`) → Validação recebimento e-mail cliente (`41160`)
   - Devido ou Indevido? `customfield_19805` = Devido (`22182`)
   - Funcionalidade `customfield_18681` = Atendimento - E-mail (`28569`)
   - Grau do Impacto `customfield_19493` = Alto - Impactou Operação (`20700`)
   - Ofensor do Chamado `customfield_21097` = `["zendesk_validação_de_e_mail"]`
   - Resolução do chamado `customfield_18429` = Envio de orientações (devido) (`18253`)
   - Tipo de chamado `customfield_18460` = Suporte a operação (`18048`)

> [!warning] Macrotema e Microtema obrigatório (desde nov/2026)
> A transição para Em Andamento falha com "O campo Macrotema e Microtema é obrigatório" se o campo estiver vazio, e ele **não está na tela da transição** (passar em `fields` da transição dá "cannot be set"). Preencher antes com `editJiraIssue`: `customfield_43868` = `{"id": "69249", "child": {"id": "69250"}}` (Outros → Macrotema e Microtema não mapeados, o mesmo do PRC-153105). Visto no PRC-155848.

> [!note] Atribuição
> No `editJiraIssue`, passar o responsável como `{"accountId": "..."}`: a string pura com o accountId voltou sem erro e não atribuiu (PRC-155848).

### Mensagem padrão

> @<reporter da PRC>, o e-mail do cliente (`<email do remetente>`) chegou até nós, mas caiu no **spam** da caixa `atendimento.experts@contabilizei.com.br`, por isso não virou ticket. Você mesmo(a) consegue resgatá-lo pelo formulário de resgate de e-mails do spam:
>
> https://sites.google.com/contabilizei.com.br/resgate-emails-spam
>
> Como usar:
> 1. Acesse o link com a sua conta `@contabilizei.com.br`.
> 2. Em **E-mail do cliente**, informe o e-mail remetente (`<email do remetente>`) e clique em **Resgatar e-mail**.
> 3. O formulário tira do spam a mensagem mais recente desse remetente, **desde que ela tenha caído no spam nos últimos 30 dias** (depois disso o Google a apaga; nesse caso, peça ao cliente para reenviar o e-mail e execute de novo), e a devolve para a caixa de entrada do `atendimento.experts@` (o ticket é criado no Zendesk), e encaminha uma cópia para o seu e-mail. Se o cliente enviou mais de uma mensagem, execute de novo para cada uma.
> 4. Se a cópia não chegar em alguns minutos, olhe a sua própria pasta de spam.
> 5. Se o formulário retornar **"Nenhum e-mail no spam"**, abra um novo chamado informando isso (e, se o cliente tiver recebido alguma mensagem de erro ao enviar, anexe-a), pois nesse caso o problema pode estar no provedor Microsoft (Outlook) do cliente, e não na nossa caixa.
>
> Nos próximos casos de cliente que não consegue enviar e-mail para o atendimento, o formulário pode ser usado direto, sem abrir PRC. Estamos encerrando este chamado vinculado à ACR PRD-167733.

> [!note] Variação: remetente Outlook sem bounce (PRC-156271, nov/2026)
> Remetente `@outlook.com`, sem NDR relatado e sem resgate rodado na planilha de log. Tratado como este caso (spam da nossa caixa), mas o provedor é o típico do [[PRD-168171 - Cliente não consegue enviar email - bloqueio de spam no provedor do cliente|PRD-168171]]. Por isso o item 5 da mensagem padrão: se o formulário retornar "Nenhum e-mail no spam", quem abriu abre um novo chamado, que provavelmente cai no PRD-168171.

> [!note] Variação: dois remetentes no mesmo PRC, relatado pelo WhatsApp (PRC-156498, dez/2026)
> Dois clientes (hotmail + gmail) no mesmo chamado, sem print do envio (a descrição dizia "sem print", embora houvesse 3 anexos), aberto pela Bolt. Os tickets citados eram de WhatsApp: o cliente avisava lá que tinha enviado e-mail e ninguém respondeu, e não havia ticket de e-mail dos remetentes. Tratado como este caso, com a mensagem padrão listando os dois remetentes (o formulário roda uma vez por remetente). A mention do reporter só funciona em HTML (`<span data-type="mention" data-user-id="...">`); a sintaxe `[~accountid:...]` em markdown sai como texto.

> [!note] Variação: PRC reaberto pedindo a causa (PRC-156514, dez/2026)
> Minutos depois de fecharmos o PRC-156498 com a mensagem padrão, a mesma relatora abriu outro PRC com os mesmos tickets e clientes pedindo "a causa do bloqueio", porque o cliente reclama todo mês. O log do formulário mostrou que ela já tinha resgatado com sucesso um dos remetentes (com um endereço diferente do citado no chamado, `afvspindola_consultores@` em vez de `afvspindola@`). Tratar como duplicado: a causa é a da ACR PRD-167733, e a ação para remetente recorrente é a whitelist (admin do Google Workspace). Fechado pelo padrão de duplicado do `_prcs-indice` (título com `[DUPLICADO]`, link `Duplicate` com a original, `Problem/Incident` com a ACR, comentário e `Archived` 201 direto do Backlog, sem os campos do Solved), e os remetentes recorrentes foram comentados na PRD-167733 para a whitelist. Conferir sempre o log antes de responder, pelo e-mail do executor na coluna `Destino` (que é a caixa de quem rodou, não a do atendimento).

### Resposta quando o resgate não encontra o e-mail

Quando quem abriu a PRC volta dizendo que rodou o formulário e "não resgatou nenhum" (caso do Gabriel no PRC-155848, dez/2026), responder:

> @<quem comentou>, o script de resgate só encontra e-mails que caíram no spam nos **últimos 30 dias**; depois disso o próprio Google apaga a mensagem do spam e não há mais o que resgatar.
>
> Nesse caso, o caminho é pedir para o cliente (`<email do remetente>`) fazer um **novo envio** do e-mail para `atendimento.experts@contabilizei.com.br` e, em seguida, executar o script de resgate novamente com o e-mail dele.
>
> Se mesmo assim o e-mail não for recebido, por favor abra um novo PRC com essas informações (data e horário do novo envio, o resultado do script e, se o cliente tiver recebido alguma mensagem de erro, o print dela).

O PRC continua fechado: o novo PRC, se vier, é que investiga (provavelmente o provedor do cliente, [[PRD-168171 - Cliente não consegue enviar email - bloqueio de spam no provedor do cliente|PRD-168171]], ou os *Suspended Tickets* do Zendesk).

### Resposta quando pedem para evitar que caia no spam

Quando a operação pergunta como evitar que o e-mail caia no spam, já que só fica sabendo se o cliente avisar (Cláudia Santana nos PRC-156338 e PRC-156271, dez/2026), responder que é uma **limitação do provedor (Google)**: a classificação de spam da caixa `atendimento.experts@` é do filtro do próprio Google e não temos como controlar quais e-mails ele considera spam; quando o cliente avisar que enviou e o ticket não foi criado, o caminho é o formulário de resgate. Para remetente recorrente, a exceção abaixo (whitelist) continua valendo.

### Exceções

- **Formulário não encontrou a mensagem ("Nenhum e-mail no spam"):** primeiro ver se o envio tem mais de 30 dias (aí é reenvio + novo resgate, ver "Resposta quando o resgate não encontra o e-mail"). Se mesmo assim não vier, a orientação é abrir um novo chamado (pode ser bloqueio no provedor Microsoft do cliente, PRD-168171). Do nosso lado, as outras causas possíveis: passou da janela de 30 dias do spam do Google ou a mensagem ficou nos *Suspended Tickets* do Zendesk (ver variação do PRC-154406 acima). Olhar os suspended tickets; se não estiver lá, orientar o reenvio.
- **Fluxo anterior (antes do formulário):** a PRC era atribuída à Murieli Schrickte, que tem acesso à caixa `atendimento.experts@` e tirava a mensagem do spam manualmente. Fica só como contingência se o formulário estiver fora do ar.
- **Recorrência do mesmo remetente/domínio:** adicionar o remetente ou domínio na **regra anti-spam** do e-mail (whitelist) e, se preciso, no Zendesk.

> [!warning] Ponto em aberto
> Já houve uma resolução anterior em
> [PRD-151889](https://contabilizeicontabilidade.atlassian.net/browse/PRD-151889),
> mas novos casos continuam aparecendo. Ainda não se sabe se e-mails alterados
> do cliente são considerados no script.

> [!question] Ponto em aberto: outros endereços
> A PRC-152367 (INSPIRABOX) tem o mesmo sintoma, mas o envio foi para `suporte@contabilizei.com.br` (remetente leandroleonardi.com.br, 14/09 e 21/09/2026), não para `atendimento.experts@`. Ainda não se sabe se `suporte@` gera ticket no Zendesk e se passa pelo mesmo filtro anti-spam.

## ACR para vincular

[PRD-167733](https://contabilizeicontabilidade.atlassian.net/browse/PRD-167733)
— Análise de Bloqueio e Whitelisting dos e-mails no Canal de Atendimento

- PRC de exemplo: [PRC-148705](https://contabilizeicontabilidade.atlassian.net/browse/PRC-148705)
