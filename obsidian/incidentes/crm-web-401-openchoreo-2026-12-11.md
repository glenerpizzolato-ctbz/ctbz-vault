---
name: crm-web-401-openchoreo-2026-12-11
description: "Queda geral dos chatbots e apps do Zendesk em 11/12/2026 (13:49–14:32 BRT): uma regra de WAF fez o crm-web (versão openchoreo) responder 401 em /crm/rest/auth/*; 334 conversas/332 telefones receberam erro no bot e ~1.680 CNPJs/1.800 tickets nos apps impactados"
metadata:
  type: reference
tags:
  - incidente
  - crm-web
  - openchoreo
  - ultimate
---

# crm-web 401 na versão openchoreo (2026-12-11)

## Sintoma

Erro geral nos chatbots (Ultimate) e nos apps do Zendesk dos agentes, sem incidente da Zendesk. O `ultimateai-webhook` não registrou nenhum `Technical Error`, então a plataforma Zendesk estava ok. O problema era do nosso lado: toda chamada do `atendimento-zendesk` (API e workers `atz-worker-*`) ao crm-web pelo Kong voltava 401 (`buscar-por-telefone-e-cnpj`, `bots/whatsapp/dados-cliente/basico-padrao`, `apps/dados-cliente/*`, diagnóstico etc.).

## Causa

- No log do Kong (`contabilizei-prod-01`), `upstream_status=401`: o 401 vinha do crm-web, não do gateway (apikey ok).
- No request log do App Engine (`contabilizeiapp`, `resource.type="gae_app"`, `module_id="crm-web"`), os 401 saíam da versão **`openchoreo`** (a versão que encaminha para o OpenChoreo, log `forwarded request`). Ela recebia 100% do tráfego desde 2026-12-08 e respondia 200 normalmente até 16:48Z; às 16:49Z passou a recusar o `auth_token` (~97% de 401, atingindo os consumers `atendimento.ctbz.com.br-to-crm-web`, `sso-auth-token-to-crm-web` e `abertura-to-crm-web`).
- Gatilho exato não confirmado. O mais próximo no audit log foi o deploy do `plataforma-web` (pipeline, UpdateService às 16:42Z e 16:45Z, versão 5-0-1544 apagada às 16:45Z). As regras de firewall do secops (a partir de 16:51Z) vieram depois do início e não explicam o 401.
- Resolução: às 17:29Z o Gabriel Ganassin mudou o tráfego do crm-web para a versão `5-0-346` (App Engine nativo), e a partir das 17:30Z tudo voltou a 200.

> [!IMPORTANT]
> Causa confirmada pelo time depois: **uma regra de WAF adicionada** barrava as requisições, e o crm-web (versão `openchoreo`) respondia 401. A seção abaixo é o rastro de diagnóstico, feito antes da confirmação; a troca de versão às 17:29Z coincidiu com a correção.

## Janela de impacto

16:49Z–17:30Z (13:49–14:30 BRT) no crm-web; o Grafana da Ultimate ainda mostrou `API Integration Fallback Scenario Triggered` até 14:32 BRT.

## Clientes impactados (levantamento)

CSV consolidado (uma linha por cliente), gerado localmente e não versionado (tem dado de cliente), com três fontes da janela:

- **Bot de WhatsApp (515 telefones, 36 com CNPJ)**: sessões que começaram no bot (`GET /zendesk/api/v1/bots/whatsapp/mensagem/ativa?telefoneCliente=...` no LB `logs/requests`), mais telefone e CNPJ do body nos erros 401 dos workers (`config.data` do AxiosError). O POST da Ultimate em `bots/whatsapp/dados-cliente/buscar-por-telefone` falhou 506 vezes, no mesmo volume das sessões, então quase toda sessão da janela foi afetada.
- **Apps do Zendesk dos agentes (1.874 CNPJs/processos, 1.798 tickets)**: CNPJ ou `uidc` do processo de abertura na URL e o ticket no `referer` (`/agent/tickets/<id>`) do log do Kong com `upstream_status=401`.

**Refinamento (confirmação por conversa):** a contagem certa do bot não é "quem iniciou sessão", e sim quem **recebeu** a mensagem de erro. Ela sai das linhas `NotificarAgente*` do `atz-worker-webhooks-prd` (bot mandou "Sistema temporariamente indisponível…", 540 vezes na janela) e do `MonitoramentoMensagensSistemaIndisponivelService` (`ERRO_REQUISICAO_API_BOT`, 528). Resultado: 334 conversas / 332 telefones, 100 delas com ticket. O `idConversation` do `GET .../mensagem/ativa` é o id da conversa do Sunshine, usado no link dos logs da Ultimate ([[logs-conversa-ultimate]]). Armadilhas: o mesmo celular aparece com e sem o 9º dígito (deduplicar); após 14:33 ainda saem alguns erros em filas da AIDA, que não são do incidente. Nos apps, o telefone vem do `telefoneSolicitante` das linhas `NotificarAgente*` pelo `ticketId` (1.213 de 1.677).

**Versão final (conversas travadas, por API):** 302 conversas / 301 telefones, entregues na planilha do Google Sheets do levantamento (aba "Conversas travadas"). Para achar **todas** as mensagens de travamento, e não só um texto, compare os textos do bot (`textoUltimaMensagemAgenteOuBot` com `origemUltimaMensagem` BOT*) da janela com a mesma janela do dia anterior: aqui subiram "Sistema temporariamente indisponível" (298 x 0) e "Seu plano atual não possui atendimento via WhatsApp" (4 x 0, desvio de fluxo porque a consulta do plano falhou). "Prezado(a) cliente, identificamos uma instabilidade…" foi aviso de contingência, não travamento. Para a API: as chamadas da Ultimate e dos apps do Zendesk saem dos mesmos IPs (`89.30.68.*` e `206.41.74.*`, filtro `httpRequest.remoteIp` no LB). Do bot são o POST `crm-web .../bots/whatsapp/dados-cliente/buscar-por-telefone` (500 x 401, sem identificador na URL, então foi ligado à conversa pelo horário da mensagem de erro, 0–20 s antes), `experts/cnpj` e `bots/chat/temas`. `timeline`, `whatsapp-ativo/empresas`, `relacionamento` e `concierge` são dos apps.

Script de consolidação reaproveitável: um parser simples sobre `gcloud logging read --format=value(...)` do Kong e do LB e `--format=json` dos workers (campos `config.url`, `config.data`, `config.params`).

## Como diagnosticar de novo

```bash
# status do crm-web por minuto, visto pelo Kong
gcloud logging read 'resource.type="k8s_container" AND jsonPayload.upstream_host="crm-web.contabilizeiapp.gae.ctbz.prd" AND jsonPayload.uri:"/crm-web/crm/rest/auth/" AND timestamp>="<início>"' --project contabilizei-prod-01 --format='value(timestamp.date("%H:%M",tz="UTC"),jsonPayload.upstream_status)' | sort | uniq -c
# qual versão do App Engine respondeu
gcloud logging read 'resource.type="gae_app" AND resource.labels.module_id="crm-web" AND protoPayload.resource:"/crm/rest/auth/" AND timestamp>="<início>"' --project contabilizeiapp --format='value(protoPayload.versionId,protoPayload.status)' | sort | uniq -c
# mudanças de tráfego/deploy (gcloud app versions list não tem permissão; o audit log tem)
gcloud logging read 'protoPayload.serviceName="appengine.googleapis.com"' --project contabilizeiapp --format='value(timestamp,protoPayload.methodName,protoPayload.authenticationInfo.principalEmail,protoPayload.resourceName)'
```

Planilha das conversas travadas: https://docs.google.com/spreadsheets/d/17WEp1Mn67v5_cAWFN4AzheJc9o2wivGEWMYLtnyTmRo/edit (aba "Conversas travadas"). Evidência de performance: [[2026-12-11-incidente-waf-crm-web-chatbots]].

Relacionadas: [[eventos-de-erro-ultimate]], [[processo-incidentes-ip]].
