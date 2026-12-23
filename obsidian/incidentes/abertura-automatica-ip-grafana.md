---
name: abertura-automatica-ip-grafana
description: "Como um alerta do Grafana vira IP no Jira (contact point opsgenie → JSM Ops → IP pelo app Suporte Tecnologia), quais contact points abrem IP e por que o alerta de Technical error da Ultimate não abriu o IP-4361"
metadata:
  type: reference
tags:
  - incidentes
  - grafana
  - jsm-ops
  - ultimate
---

# Abertura automática de IP a partir do Grafana

## Como funciona

- Os IPs automáticos (título `[Grafana]: 🔴 <b>...</b> · ...`) são criados pelo app **Suporte Tecnologia** (reporter), com a descrição no formato do JSM Ops/Opsgenie (`Alias`, `ID`, `Tags`, `Owner`, `Details`, `Action: Create`, `Source:Grafana`, `Squad:`, `Detalhamento:`) e com "Quem identificou a falha?" = Alertas automáticos. Ex: IP-4362, IP-4364, IP-4378, IP-4379, IP-4385 (todos do time de notas).
- O caminho é: regra do Grafana → contact point do tipo `opsgenie` apontando para `api.atlassian.com/jsm/ops/integration/v2/alerts` (JSM Operations) → integração no JSM Ops que abre o IP no Jira.
- O contact point `CTBZ-ALERT-POC-CENTRALIZADOR-NOTAS` (pasta "POC Centralizador") tem duas integrações: Google Chat e opsgenie (template `poc.centralizador`, `sendTagsAs: both`, `autoClose: true`). É dele que saem os IPs automáticos hoje.

## Alertas da Ultimate (time Canais)

- Grafana: https://grafana.ctbz.com.br, regras no grupo "UltimateAI Jornada (every 1m)", métrica de log `logging_googleapis_com:user_ultimateai_events` do Cloud Run `ultimateai-webhook` (projeto `atendimento-canais-prd`).
- Cada alerta existe em duas versões: `• CHAT` (receiver `EXPERTS`, Google Chat) e `• OPSGENIE` (receiver `ATENDIMENTO CANAIS`, labels `Contact: Opsgenie`, `team: canais`, `service: ultimateai-webhook`). Ex: `UltimateAI - Technical error enviado no chat (≥10 em 5 min) • OPSGENIE` (uid `dfzuj16itedc0d`), expr `sum by (bot)(increase(...{event=~"(?i)technical.?error"}[5m]))`.
- São 7 regras sobre `ultimateai_events` (verificado em 04/11/2026): 4 `• CHAT` (falha de integração por `integration_id, bot`, falha de escalonamento, Technical error e Action Failed ≥50 em 5 min) e 3 `• OPSGENIE` (as mesmas, sem o Action Failed). Todas agrupam por `bot` e nenhuma filtra bot, então um bot novo que ligue o webhook (como o `chat main` em 04/11/2026) entra nos alertas sem mexer no Grafana.
- O contact point `ATENDIMENTO CANAIS` é só opsgenie (mesma URL do JSM Ops), mas com template `ctbz.message.2`, `sendTagsAs: tags` e `autoClose: false`, e com outra API key/integração no JSM Ops.
- **No IP-4361 (03/11/2026)** a regra OPSGENIE disparou às 08:18:30 (bot `[prod] ctbz wpp main`) e às 08:27+ (fina + avisos), mas nenhum IP foi aberto: o alerta saiu do Grafana e o que falta está do lado do JSM Ops (a integração de `ATENDIMENTO CANAIS` não abre IP como a do POC Centralizador de notas). O IP foi aberto manualmente às 08:59.

- **Entrega ao JSM Ops (verificado em 04/11/2026):** o status dos receivers (`/api/alertmanager/grafana/config/api/v1/receivers`, que guarda só a última tentativa) mostrava o `ATENDIMENTO CANAIS` com último envio ao JSM Ops em 04/11 às 11:10, em 285 ms e sem erro. Isso indica que a API key é válida e que o JSM Ops aceitou a requisição, mas segundo o Gabriel nenhum alerta da Ultimate apareceu do lado dele. Mesmo assim, nenhum IP foi aberto: entre 03/11 e 04/11, o app Suporte Tecnologia só abriu IPs de notas (Grafana) e do contabilizeiapp (Stackdriver). A entrega do dia 03/11 em si não fica no histórico do Grafana.
- Existe também o contact point `CTBZ-ALERT-POC-CENTRALIZADOR-CANAIS-XP`, só com Google Chat (template `poc.centralizador`) e sem integração com o JSM Ops. Ele parece o começo do caminho 2 (o centralizador de Canais).

## Contact points de Canais (atualizado em 09/11/2026)

- **`ATENDIMENTO CANAIS - V2`** (uid `dg3sqy9a1xhj4a`, descrição "CONTACT POINT DO TIME ATENDIMENTO CANAIS - COFFEE-4106"): o contact point **certo** do time, criado pelo DevOps no [EC-1704](https://contabilizeicontabilidade.atlassian.net/browse/EC-1704) (concluído em 09/11/2026). Tipo opsgenie, URL do JSM Ops, ligado à **integração nova de Canais** no JSM Ops (criada pelo Gabriel Egydio). É para ele que vão as regras que devem abrir IP.
- **`ATENDIMENTO CANAIS`** (uid `afrmcs26q6800a`, descrição "CONTACT POINT REFERENTE AO TIME / EXPERT"): o antigo, **mantido**. Está ligado à integração de **Experts**, nome do time antes da migração para "Atendimento Canais", e não abre IP. Continua com as 9 regras de hoje, que migram aos poucos para o V2.
- Em 09/11/2026 o V2 foi criado com a mesma configuração do antigo (template `ctbz.message.2`, `sendTagsAs: tags`, `autoClose: false`, `overridePriority: false`). No mesmo dia recebeu as duas regras novas de Technical error (3+ bots e volume), ainda sem prioridade P1/P2, e o DevOps ligou o `overridePriority: true` (a prioridade passa a vir do label `og_priority` da regra). Em 16/11/2026, depois de uma semana de validação sem nenhum disparo, as duas regras receberam o label `og_priority: P1` e passaram a abrir IP: ver [[proposta-ajuste-alerta-ultimate-ip]].

## As 9 regras do contact point antigo nunca abriram IP (verificado em 09/11/2026)

- Histórico do Grafana (desde 11/10/2026, limite de retenção): as 9 regras do `ATENDIMENTO CANAIS` dispararam **158 vezes** e nenhuma abriu IP. No Jira, nenhum IP automático do Grafana (reporter Suporte Tecnologia) é de Canais/Experts; todos são do time de notas.
  - Falha em chamadas a dependências (401/403/5xx): 91 disparos (último 04/11).
  - HTTP Error % • CANAIS: 28 (último 09/11).
  - Webhook respondendo erro (Ultimate): 15 (padrão diário às 20h40, último 25/10).
  - Technical error (Ultimate): 12 (todos no IP-4361).
  - Falha de integração (Ultimate): 12 (último 06/11).
  - /telefone 502, escalonamento, CSAT e CPU do Postgres: 0.
- Dois motivos se somam: a integração de Experts não abre IP, e nenhuma das 9 tem `severity`/prioridade (chegariam como P3 mesmo numa integração que abre IP).
- **Não migrar em bloco com prioridade:** com P1/P2, só "Falha em chamadas a dependências" teria aberto ~91 IPs em um mês. Caminho recomendado: como fizemos com as regras novas (validadas sem prioridade de 09/11 a 16/11/2026 e depois P1), mover as regras para o V2 ainda sem prioridade (P3, só registro no JSM Ops, permitindo aposentar a integração de Experts) e dar P1/P2 regra a regra, só depois de analisar o histórico de cada uma, como foi feito com o Technical error ([[proposta-ajuste-alerta-ultimate-ip]]).

## Origem das 9 regras do contact point antigo (verificado em 09/11/2026)

| Regra | O que mede (fonte) | Repositório(s) |
|---|---|---|
| UltimateAI - Technical error / Falha de integração / Falha de escalonamento | log-based metric `ultimateai_events` do Cloud Run `ultimateai-webhook` (`atendimento-canais-prd`); os eventos vêm dos bots da Ultimate | `ultimateai-webhook` (receptor; a origem real é a Ultimate) |
| UltimateAI - Webhook respondendo erro | `run.googleapis.com/request_count` 4xx/5xx do Cloud Run `ultimateai-webhook` | `ultimateai-webhook` |
| Ultimate AI - /telefone - 502 recorrente | logs (Loki) do `bots-api` no GKE (namespace `atendimento-canais-prd`), rota `/ultimate-ai/v1/telefone` com status 502, ignorando Bruno/curl/Postman | `bots-api` (o 502 vem de falha no `contato-service`) |
| HTTP Error % • CANAIS | métricas OTel no Mimir (`http_server_*_count`, 5xx) de 9 serviços, fora de dev | `bots-api`, `canais-adk`, `contabilizei-agents`, `contato-service`, `email-service`, `experts-ms-nps`, `experts-nfs`, `microsservico-agrupamento-guias`, `zendesk-agents` |
| Falha em chamadas a dependências (401/403/5xx) | métricas OTel no Mimir (`http_client_request_duration_seconds_count`, por `service_name` e `server_address`): chamadas de saída desses 9 serviços | os mesmos 9 (o erro é da dependência chamada) |
| CSAT • Taxa de erro do ativo WhatsApp | métricas `csat_ativo_status_total`/`csat_ativo_enviado_total` (namespace `experts-prd`), erro ≥10 por `csat_source` em 1h | `experts-service` (`src/consumers/survey-csat/ativo-status/`, `src/domain/survey-csat/publish-ativo.ts`) |
| High CPU Usage • Postgres | `cloudsql.googleapis.com/database/cpu/utilization` das instâncias `contabilizei-experts`, `atendimento-canais` e `contabilizei-issue` | instância `atendimento-canais`: `bots-api`, `contato-service`, `email-service`, `microsservico-agrupamento-guias`; `contabilizei-experts`: `experts-service`, `experts-nfs`; `contabilizei-issue`: `ticketing-service` |

- Há clones duplicados em `~/repositories` de dois desses serviços: `zendesk-agents` (grupos `ctbz/atendimento/geral` e `ctbz/experts/atendimento-canais`) e `microsservico-agrupamento-guias` (grupos `ctbz/fiscal-impostos/geral` e `ctbz/experts/atendimento-canais`). O `service_name` do alerta é o mesmo nos dois; não foi confirmado qual grupo é o que está deployado hoje.

## Situação em 04/11/2026: a integração não existia

- O Gabriel Egydio confirmou que **não havia nenhuma integração de Canais no JSM Ops**. A API key do `ATENDIMENTO CANAIS` é da integração de Experts, que não abre IP. Era o elo que faltava desde que o time trocou de nome, de "Experts" para "Atendimento Canais".
- O andamento (feito, decisão e pendências) está na sub-task [IP-4383](https://contabilizeicontabilidade.atlassian.net/browse/IP-4383) (Criar monitoramento), do plano de ação IP-4381.
- O Gabriel criou a integração nova, e a API key está com ele e com o Glener.
- Só o time de **DevOps** tem permissão para criar ou editar contact points no Grafana. Para criar o contact point com a nova key foi aberto o chamado [EC-1704](https://contabilizeicontabilidade.atlassian.net/browse/EC-1704) (projeto Engenharia Cross, portal 1213 do service desk). Antes ele tinha sido aberto como SS-10602, no portal 1180, mas foi reaberto no time certo; o EC-1704 é a referência.
- **Decisão (04/11/2026): criar um contact point novo e não alterar o `ATENDIMENTO CANAIS`.** Mudar a API key ou a configuração do existente afetaria de uma vez as 9 regras que apontam para ele (Ultimate, CSAT, CPU do Postgres, HTTP Error %, dependências), com risco de quebrar algo. O contact point novo, com a integração nova do JSM Ops, recebe primeiro as regras que devem abrir IP (a começar pelo Technical error da Ultimate). As demais migram aos poucos, conferindo regra a regra que o alerta chega e abre o IP. O `ATENDIMENTO CANAIS` só é desativado quando nenhuma regra apontar mais para ele.
- Ainda falta, mesmo depois do contact point: a prioridade (as regras de Canais sem `severity` chegariam como P3) e o padrão do centralizador (template `poc.centralizador`, `sendTagsAs: both`, `autoClose: true`).

## O que chegou em cada destino no IP-4361 (03/11/2026)

- **Google Chat (versão `• CHAT`)** chegou no espaço **Engenharia Canais | Grafana** (https://chat.google.com/room/AAAAqIkGXVw), postado pelo app "Quickstart Webhook". "UltimateAI - Technical error enviado no chat • CHAT" apareceu às 08:19, 08:29, 08:34, 08:49, 08:54 e 09:59, com até 281 mensagens de erro técnico em 5 min no bot `[prod] ctbz wpp main` e de 7 a 16 no `fina + avisos`. O time percebeu pelo chat às 08:52, e o IP foi aberto manualmente às 08:59.
- **JSM Ops (versão `• OPSGENIE`, contact point `ATENDIMENTO CANAIS`):** a regra disparou no mesmo horário. Histórico em https://grafana.ctbz.com.br/alerting/grafana/dfzuj16itedc0d/view?tab=history (pasta Experts): bot `[prod] ctbz wpp main` ficou em Alerting de 08:18:30 a 11:14:30; `fina + avisos` oscilou entre 08:27:30 e 11:29:30. As tags enviadas foram os labels no formato `chave:valor` (`alertname`, `bot`, `Contact:Opsgenie`, `Nivel:jornada-ultimate`, `Team:Canais`, `team:canais`, `service:ultimateai-webhook`, `grafana_folder:Experts`), mas o Gabriel não recebeu nenhum alerta da Ultimate. Ou a API key do `ATENDIMENTO CANAIS` é de uma integração que não é a dele (antiga, de outro time ou sem a ação de abrir IP), ou o alerta chegou e ficou como P3, sem destaque. As duas coisas precisam ser corrigidas.

- Em 04/11/2026 o Gabriel buscou `source: Grafana AND tags: "team:canais"` no JSM Ops e não achou nada. A busca está coerente com o que o Grafana envia, mas só cobre os alertas dos times que ele enxerga. A checagem definitiva são os logs da integração dona da API key do `ATENDIMENTO CANAIS`.

## Prioridade: só P1/P2 abre IP

- Segundo o **Gabriel Egydio** (responsável pelo JSM Ops e pela integração alertas → IP), o JSM Ops só abre o IP automaticamente quando o alerta chega como **P1 ou P2**. Alerta que chega como P3 fica só no JSM Ops.
- No dia 03/11 só chegaram ao time de Canais dois alertas, os dois via integração do **Stackdriver** e como P3, por isso não viraram IP. Eram de CPU e memória do serviço `contabilizei-crm-atendimento-zendesk`, outro assunto. Nenhum alerta da Ultimate vindo do Grafana chegou ao Jira.
- No Grafana, nenhum contact point opsgenie usa `overridePriority` (verificado em 04/11/2026), então a prioridade não vem do label `og_priority`. As 106 regras de notas têm o label `severity` (`critical` ou `warning`, uma regra de cada por SLI) e enviam as tags como `both`. Hipótese ainda não confirmada: a integração do POC Centralizador converte `severity=critical` em P1/P2.
- As 9 regras do `ATENDIMENTO CANAIS` (Ultimate, CSAT, CPU do Postgres, HTTP Error %, dependências) **não têm o label `severity`**: só `Contact`, `Team`/`team`, `Nivel` e `service`. Sem ele, chegariam como P3 (o padrão).
- Como corrigir: definir a prioridade dos alertas de Canais (pelo label `severity: critical`, no padrão do centralizador, ou com `overridePriority: true` e a anotação `og_priority: P1|P2`) e mandá-los por uma integração que chegue ao JSM Ops do time. Confirmar com o Gabriel qual dos dois caminhos a integração aceita e se a API key do `ATENDIMENTO CANAIS` ainda é usada.

## Como o Grafana manda a prioridade ao JSM Ops (código do notifier opsgenie, verificado em 09/11/2026)

- Fonte: `grafana/alerting`, `receivers/opsgenie/v1/opsgenie.go`. O Grafana só envia o campo `priority` quando o contact point tem **`overridePriority: true`**. Nesse caso ele lê o **label** `og_priority` da regra (não a anotação, apesar de a UI e um comentário do código falarem em anotação).
- Valores aceitos: `P1` a `P5`, exatamente. Valor inválido ou ausente faz o campo sair do payload, sem aviso, e o JSM Ops usa o padrão P3. O valor é validado antes do template, então **não dá para usar prioridade dinâmica** (ex: P1 se passar de X, P2 abaixo disso); para isso são duas regras com labels diferentes.
- O label precisa ser **comum a todo o grupo de notificação** (`CommonLabels`): o Grafana cria um alerta no JSM Ops por grupo (o `group_by`, hoje `alertname` + `grafana_folder`), não por instância. Se instâncias do mesmo grupo tiverem `og_priority` diferentes, o campo some. Nas regras novas da Ultimate cada regra é um grupo, então não há conflito.
- Deduplicação: o `alias` enviado é o hash do grupo, fixo enquanto o grupo existir. Com `autoClose: false` (V2 hoje), o alerta continua aberto no JSM Ops depois de resolvido, e um novo disparo do mesmo grupo cai no mesmo alerta aberto (só aumenta o contador) em vez de abrir outro, o que evita IPs repetidos.
- Limitação na CTBZ: `overridePriority` é configuração do contact point, que só o DevOps edita. **No V2 foi ligado pelo DevOps em 09/11/2026** (conferido na API de contact points; o `ATENDIMENTO CANAIS` antigo continua com `false`). Com isso, basta pôr o label `og_priority: P1|P2` na regra, o que o time consegue editar na pasta Experts (feito em 16/11/2026 nas duas regras de Technical error da Ultimate, com `og_priority: P1`). Alternativa sem DevOps: a própria integração do JSM Ops definir a prioridade a partir das tags (ex: `severity:critical` → P2), configurada pelo Gabriel. É o que parece acontecer no time de notas, que abre IP sem `overridePriority` (a confirmar).

## Armadilha: "Unused" na tela de contact points

- Na tela de contact points (`/alerting/notifications`), o selo **Unused** só considera as **notification policies**. Ele ignora as regras que escolhem o contact point direto, pelo roteamento simplificado (`notification_settings.receiver`), que é como o Grafana da CTBZ funciona: nenhuma policy aponta para os contact points de atendimento.
- Por isso, `ATENDIMENTO CANAIS` aparece como Unused mesmo sendo usado por 9 regras e tendo enviado hoje sem erro (verificado em 04/11/2026). O mesmo acontece com `CTBZ-ALERT-POC-CENTRALIZADOR-ATENDIMENTO` (6 regras, Google Chat) e `Radar Atendimento` (6 regras, Google Chat). Para saber se um contact point está mesmo em uso, ver as regras (`/api/v1/provisioning/alert-rules`) e a última entrega (`/api/alertmanager/grafana/config/api/v1/receivers`).

## Acessos

- Responsável pelo JSM Ops e pela abertura automática de IP: **Gabriel Egydio**.
- **Opsgenie × JSM Ops:** é o mesmo produto em duas fases. O Opsgenie standalone (`*.app.opsgenie.com`, API `api.opsgenie.com`) está sendo descontinuado pela Atlassian, e as funções dele passaram para o JSM Ops, dentro do Jira. A API foi mantida compatível, então o tipo de contact point no Grafana continua se chamando `opsgenie`. O que define o destino é a `apiUrl`: todos os contact points opsgenie da CTBZ apontam para `api.atlassian.com/jsm/ops/...`, ou seja, para o JSM Ops.
- **JSM Ops** = Jira Service Management Operations, o antigo Opsgenie, que a Atlassian incorporou ao Jira Service Management. É um módulo dentro do próprio site Jira (https://contabilizeicontabilidade.atlassian.net/jira/ops), não outra plataforma. Ele cuida de alertas, plantão (on-call), escalonamento e integrações (cada integração tem uma API key e regras de ação, como abrir um IP). Para acessar, é preciso uma licença de agente do Jira Service Management e ser membro do time de Ops dono da integração. Quem concede é o admin do site Atlassian ou do JSM.
- No Grafana, a conta do Glener é `Viewer` (org Contabilizei): dá para ler regras, contact points e histórico pela API (`/api/v1/provisioning/alert-rules`, `/api/v1/provisioning/contact-points`, `/api/v1/rules/history?ruleUID=...&from=&to=`, com a sessão do navegador). Apesar de Viewer, tem `alert.rules:write` na pasta Experts (verificado em 09/11/2026): pode criar e editar as regras dela, mas não contact points.
- A tela de alertas do JSM Ops (`/jira/ops/alerts`) não carrega para a conta do Glener ("Não foi possível carregar os alertas"): sem acesso ao JSM Ops.
- A configuração dos alertas não está versionada em nenhum repositório de `~/repositories`.

## Simulação de 90 dias: quantos IPs as 9 regras teriam aberto com P1/P2 (11/11/2026)

- Método: queries de cada regra reexecutadas no `/api/ds/query` do Grafana (sessão do navegador), de 13/08 a 11/11/2026, passo de 1 min (5 min para CPU e CSAT), com o limiar e o `for` de cada regra. Antes de 11/10 vale a simulação; de 11/10 em diante, o histórico real (`/api/v1/rules/history`). Um IP por episódio da regra inteira (o JSM Ops agrupa por `alertname`), juntando disparos a menos de 4h (supõe o alerta fechado entre episódios; com `autoClose: false` pode ser menos, se ninguém fechar).
- Cobertura: Mimir, Loki e Cloud SQL têm os 90 dias; a métrica `ultimateai_events` só existe desde 30/09 e a do CSAT desde 27/10.
- Calibração com o histórico real: Webhook e Technical error batem; HTTP Error % e Falha de integração ficam abaixo do real (a simulação perde o `canais-adk` de baixo volume de 12 a 15/10 e alguns disparos curtos), então os números delas são piso.

| Regra | IPs estimados em 90 dias | Dias com disparo | Leitura |
|---|---|---|---|
| Falha em chamadas a dependências | ~52 | 42 | Ruído; 80% vem do `experts-nfs` (→ contabilizeiapp, back-worker, central-clientes, api.atlassian.com). Coincide com IP-3942 (04/09) e talvez IP-3756 (21/08). |
| HTTP Error % • CANAIS | ≥34 | ≥31 | Ruído; quase tudo `canais-adk` e `experts-nfs`. Coincide com IP-4052 (21/09, NFEXP) e IP-4428 (09/11). |
| Webhook respondendo erro | 26 | 25 | Ruído puro: diário entre 20h e 21h30, de 30/09 a 25/10, depois parou. |
| Falha de integração | ≥9 | 8 | Instabilidade de integração específica; 01/10 e 03/11 (à tarde). |
| Technical error (≥10 por bot) | 2 | 2 | 03/11 = IP-4361 (verdadeiro); 01/10 15:18, 5 min, pico 16 (falso positivo). |
| Falha de escalonamento | 1 | 1 | 01/10, 12:55–14:30 (dia de entrada do webhook/IP-4097). |
| High CPU • Postgres | 0 | 0 | Só um quase-disparo em 09/11 09:27 (`contabilizei-experts`, 0,86→0,96 por ~5 min), que o Grafana não disparou. |
| /telefone 502 | 0 | 0 | — |
| CSAT ativo WhatsApp | 0 | 0 | Métrica só desde 27/10. |

- Total: ~124 IPs automáticos em 90 dias, contra uns 5 incidentes reais de Canais no período (IP-3756, IP-3942, IP-4052, IP-4097, IP-4361, IP-4428). Só o Technical error tem relação limpa com incidente; dependências e HTTP Error % precisariam de outro desenho (por serviço, `for` maior, excluir `experts-nfs`/`canais-adk` ou limiar de volume) antes de ganhar P1/P2.

## Como testar a abertura automática do IP (validado em 16/11/2026, sem disparar)

- **Botão "Test" do contact point: não dá para a conta do Glener.** O teste de contact point exige `alert.notifications:write`, que só o DevOps tem; a conta tem só leitura em contact points e políticas (Grafana 11.2.0). O DevOps pode testar o `ATENDIMENTO CANAIS - V2` com label customizado `og_priority: P1` no próprio formulário de teste.
- **Regra temporária: dá.** A conta tem `alert.rules:create/write/delete` na pasta Experts (`fe83pppr9ufpcb`) e `datasources:query`. Basta uma regra com condição sempre verdadeira (ex: expressão math `1 > 0`), label `og_priority: P1`, contact point `ATENDIMENTO CANAIS - V2` e `for: 0s`, e apagá-la depois do teste.
- Cuidados: abre um **IP real** (combinar antes com o Gabriel Egydio e quem atende os IPs, e usar título "[TESTE]"); com `autoClose: false` o alerta não fecha sozinho no JSM Ops quando a regra é apagada, então precisa ser fechado à mão junto com o IP; o alias é por grupo (`alertname` + pasta), então o título diferente gera um alerta separado e não mexe nos das regras reais.

## Armadilhas vistas no incidente do experts-nfs (17/12/2026)

- **Burn rate impossível**: no Cloud Monitoring, alerta de burn rate > 10 sobre SLO de 90% nunca dispara (precisaria de 100% de erro). O limiar máximo útil é `1 / (1 - meta)`; para 90%, burn rate > 10 é inalcançável. Ex: `Burn rate on 90% - Disponibilidade` do experts-nfs.
- **`HTTP Error % • CANAIS`** (limiar > 10%, `for: 5m`) não pega 5xx que oscila em volta de 10%, e o `execErrState: OK` transforma erro de query em `Normal`. Detalhes e backtest em [[experts-nfs-sem-banco-egress-2026-12-17]] ("Revisão dos alertas").
- **Criar regra sem a API de provisionamento**: `POST /api/v1/provisioning/alert-rules` dá 403 para a conta do Glener (falta `alert.provisioning.provenance:write`). O que funciona é a API do ruler, a mesma da tela: `POST /api/ruler/grafana/api/v1/rules/<folderUID>` com o grupo inteiro (`{name, interval, rules:[{for, labels, annotations, grafana_alert:{title, condition, data, no_data_state, exec_err_state, notification_settings}}]}`); a regra fica editável pela tela. Cuidado: o POST substitui o grupo todo, então num grupo que já existe é preciso mandar as regras dele junto.
- Regras no V2 em 18/12/2026: as duas de Technical error da Ultimate (P1) e a de taxa de 5xx do experts-nfs (P3, em validação, com a cópia `• CHAT` no contact point `EXPERTS`; ver [[experts-nfs-sem-banco-egress-2026-12-17]]). O `ATENDIMENTO CANAIS - V2` é só opsgenie, sem Google Chat: regra de IP que precisa de aviso no chat ganha uma cópia `• CHAT`.

Todas as regras do time, com destino e disparos: [[grafana-alertas-experts-canais]].
