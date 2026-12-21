---
name: queda-429-instancia-unica-2026-12-07
description: "atendimento-canais-admin fora em prd em 07/12/2026 (429 'no available instance'): Cloud Run com max 1 instância e uma importação por agente (importacao-agente) que travou o event loop com CPU 100%; como diagnosticar e recuperar"
metadata:
  type: project
tags:
  - atendimento-canais-admin
  - incidentes
  - cloud-run
---

# Queda por 429 com instância única (07/12/2026)

## Sintoma

O front `atendimento-canais-admin` (Cloud Run `atendimento-canais-admin-prd`, projeto `atendimento-canais-prd`) passou a responder **429** em toda requisição a partir de **18:15:21 UTC** (15:15 BRT), com o texto "The request was aborted after waiting too long for an available instance". Nenhum 2xx desde então e nenhum log da aplicação (stdout) depois de 18:14.

## Causa

- O serviço roda com **`autoscaling.knative.dev/maxScale: 1`**, `containerConcurrency: 80`, 1 vCPU, 512 Mi. O 429 do Cloud Run aqui não é rate limit de API: é a fila do balanceador desistindo porque a única instância não atende e não pode subir outra.
- Às **18:15:12** entrou um `POST /api/emissao/importacao-agente` (corpo de ~60 KB, um `.xlsx` do lote massivo de emissão) e a CPU da instância foi a **100% e ficou** (métrica `container/cpu/utilizations` p99 = 1 de 18:15 em diante; memória estável em ~68%). Esse POST terminou em **504 após 600 s** (timeout do Cloud Run), mas o handler continuou consumindo a CPU: o Node tem um único event loop, então nenhuma outra requisição foi atendida.
- A importação por agente (`src/server/domains/emissao/importacao/`) lê o arquivo (`read-excel-file` → CSV), chama o Gemini pelo Mastra (`agente.generate` com `structuredOutput`, `errorStrategy: "warn"`) e valida a saída. As outras ~50 importações desde 02/12 levaram de 9 s a 100 s e não travaram nada. O ponto exato do laço não foi provado: sem log depois de 18:14 e sem o arquivo. Descartado: planilha com célula vazia distante (o `read-excel-file` 9.3.10 corta linhas vazias; linha 1.048.576 lida em 0,1 s). Suspeitas restantes: saída longa ou em loop do modelo com o parse parcial do structured output do Mastra, ou o conteúdo do arquivo.

## Como diagnosticar de novo

- 429 por minuto e por rota: `gcloud logging read 'resource.type="cloud_run_revision" resource.labels.service_name="atendimento-canais-admin-prd" httpRequest.status=429' --project atendimento-canais-prd`.
- A requisição que travou aparece como a lenta logo antes do primeiro 429 (o `timestamp` do log de request é o **início** da requisição; o 504 de 600 s cai no bucket de métrica ~10 min depois).
- CPU/instâncias pela Monitoring API: `run.googleapis.com/container/cpu/utilizations` (ALIGN_PERCENTILE_99) e `container/instance_count`.
- Importações concluídas deixam `jsonPayload.message="Arquivo importado pelo agente"` com `log=emissao-importacao-agente`, arquivo, tamanho e `duracaoMs`; a que travou não deixa nada.

## Como recuperar

- `gcloud run services update ... --max-instances=4` com a conta pessoal **falha** com `artifactregistry.repositories.downloadArtifacts` negado no `contabilizei-tools-production` (o mesmo de [[e2e-holerite-dev]]).
- O caminho que funciona é **re-executar o job `cloudrun-deploy-prd`** do último pipeline verde da `master` (API `POST projects/:id/jobs/:job_id/retry`), que roda com a SA do CI e cria uma revisão nova, matando a instância travada. Não muda o `maxScale`. Em 07/12 foi o job 18730219944 (retry do 18626411750): a revisão `00206-mfv` assumiu às 18:32 UTC e o serviço voltou (~17 min fora, 18:15–18:32).
- As variáveis `AUTOSCALING_*_REPLICAS` do projeto no GitLab (prd 2–4) são do deploy em Kubernetes e não valem para o Cloud Run; o `maxScale: 1` vem do componente `ctbz/devops/recursos/pipeline/ci-cd`.

## Achados do plano (07/12/2026)

- **Só subir o `MAX_INSTANCES` não tira a instância travada**: o Cloud Run não sabe que ela está presa e continua mandando requisições para ela até a `CONCURRENCY` (80), que ficam penduradas até o `TIMEOUT` (600 s). O que mata a instância é **liveness probe**: o template `templates/run.yml` do repo `pipeline` já aplica `--startup-probe` e `--liveness-probe` quando `PROBE_HTTP_HEALTH_CHECK_PATH` está definido (padrão: período 10 s, timeout 1 s, 3 falhas → reinício em ~30 s). O app já tem `GET /api/healthz`.
- A config do Cloud Run fica em `custom/ctbz/experts/atendimento-canais/atendimento-canais-admin.prd.yml` (e `.dev.yml`) do repo `ctbz/devops/recursos/pipeline`: `CPU 1`, `MEMORY 512Mi`, `CONCURRENCY 80`, `MIN_INSTANCES 0`, `MAX_INSTANCES 1`, `TIMEOUT 600`, `CPU_THROTTLING true`, sem probe.
- O alerta existente **"Cloud Run % Errors"** do `atendimento-canais-prd` conta só `response_code_class = "5xx"`; os 429 são 4xx, por isso nada disparou na queda.
- `abortSignal`/timeout na chamada do modelo não ajuda se o laço for CPU síncrona (o event loop preso não dispara o timer): para isso só worker thread com `terminate()` ou o liveness probe.
- **Já tinha acontecido antes**: em 13/11/2026, das 21:19 às 22 UTC, ~3 min de 429 "no available instance" (10 no pico de 5 min). No backtest de 30 dias, fora dessas duas quedas, zero 429.
- O app roda com `VITE_BASE_URL=/api/atendimento-canais` (Dockerfile): o healthz real é `/api/atendimento-canais/api/healthz`. Até o MR !259 ele respondia **302 para o login** (o `guardiaoMiddleware` exige JWT em tudo, menos no `/api/mcp`). O `admin.ctbz.com.br` fica atrás do IAP, então o uptime check usa a URL `*.run.app`.
- MRs (draft, 07/12/2026): [atendimento-canais-admin!259](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/259) (healthz sem JWT + `terraform/prd/monitoring.tf` com uptime check e alerta de 429 > 5 em 5 min) e [pipeline!3793](https://gitlab.com/ctbz/devops/recursos/pipeline/-/merge_requests/3793) (probes + `MAX_INSTANCES` 3 + `MEMORY` 1Gi em prd). Ordem: !259, apply do terraform depois do deploy, e então o !3793.
- **Alertas no Cloud Monitoring descartados (08/12/2026)**: o `monitoring.tf` do !259 entrou na master, mas o `terraform-resources-prd` quebrou no plan com 403 em `Error retrieving NotificationChannels`, porque a SA `pipeline-cloudrun` não tem roles de Monitoring (nada foi criado). O MR das roles ([vault-roleset!821](https://gitlab.com/ctbz/devops/recursos/vault-roleset/-/merge_requests/821)) foi fechado depois da pergunta do Thiago Geovane sobre o `uptimeCheckConfigEditor`: decidimos monitorar a disponibilidade pelo **Uptime Kuma** ([[plano-uptime-kuma]]). O arquivo sai no [atendimento-canais-admin!260](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/260).
- **Monitor no Uptime Kuma (08/12/2026)**: o alvo `https://atendimento-canais-admin-prd-852985851006.us-central1.run.app/api/atendimento-canais/api/healthz` responde `200 OK` sem autenticação (~0,4 s), então serve para um monitor HTTP(s) comum. O Uptime Kuma (`uptime-kuma.ctbz.com.br`, status page `experts`) fica atrás do Cloudflare Access (302 sem sessão), sem API aberta nem monitores como código: o cadastro é pela tela, por quem tem login, ou por chamado ao SRE ("Criação / Configuração de Monitoramento (Uptime Kuma)", SLA de 2 dias úteis). O alerta de 429 por métrica não tem equivalente no Kuma (ele só vê de fora), mas o próprio healthz devolve 429 numa queda como a de 07/12, então o monitor HTTP cobre os dois casos.
- **Exposição do Cloud Run (08/12/2026)**: o serviço está com `INGRESS: all` e `ALLOW_UNAUTHENTICATED: true` (pipeline), então a URL `*.run.app` aceita qualquer um da internet e **pula o IAP** do `admin.ctbz.com.br`; a única barreira é o `guardiaoMiddleware` (JWT), que devolve 302 para o login nas outras rotas. O healthz aberto não é a exposição, é consequência dela. O padrão do experts-service ([[uptime-kuma-monitorar-servico]]) é o serviço fechado e o Kuma passando pelo Kong com consumer `uptime-kuma-to-<serviço>`. No `kong-config`, o `prd/atendimento-canais/atendimento-canais-admin/atendimento-canais-admin.yml` existe, mas só no host interno `api-gateway.ctbz.prd`, sem key-auth, e aponta para um upstream do GKE (`atendimento-canais-admin.atendimento-canais-prd.svc.cluster.local`) que parece resto de antes da ida para o Cloud Run.
- **Healthz fechado de novo (08/12/2026)**: deixar o healthz sem JWT expôs uma rota sem autenticação para a internet (o `*.run.app` é público), o que não pode acontecer nunca. O [atendimento-canais-admin!261](https://gitlab.com/ctbz/experts/atendimento-canais/atendimento-canais-admin/-/merge_requests/261) (PRD-181630) reverte a exceção. As probes do Cloud Run aceitam 2XX e 3XX, então o 302 do login não quebra o deploy. O Kuma vai chegar pelo Kong com key-auth ([[plano-uptime-kuma]]).
- **Backtest dos alertas (08/11–07/12/2026)**: o de 429 (> 5 em 5 min, janela deslizante) dispararia 2 vezes, as duas quedas reais, sem falso-positivo. O do uptime não tem histórico; pelas rotas leves (`app-environment`, `current-user`, `my-features`) nenhuma passou de 10 s nem deu 5xx fora das duas quedas, então a estimativa também é zero falso-positivo.
- **11 crashes por falta de memória em 30 dias** (`FATAL ERROR: ... JavaScript heap out of memory`, 512 Mi), **todos desde 24/11/2026** (zero de 08/11 a 23/11; a retenção de log é de 30 dias). Em 6 havia consultas do `agents-analytics`/`agents-drill`/`agents-retencao` do mês inteiro em andamento; em 5, uma `importacao-agente` (a 503 é de quem estava em voo, não prova o culpado). Suspeita principal: em 23/11 o client do BigQuery passou a seguir todas as páginas do resultado em vez de recusar (`fix(bigquery): segue as páginas do resultado em vez de recusar`), e o período "mês atual" cresce ao longo do mês. A importação por agente também cresceu (108 num dia em 30/11, contra 10–20 antes). A memória do container não sobe aos poucos antes do crash (sem cara de vazamento): é pico de uma requisição. Cada crash derruba as requisições em andamento com 503 ("HTTP response was malformed or connection to the instance had an error"). Nenhum dos dois alertas novos pega isso (a instância volta em segundos).
- **Bug à parte**: importação por agente de PDF falha (16/11/2026) porque a data URL do arquivo ganha o base do app na frente (`/api/atendimento-canaisdata:application/pdf;base64,...`) e o Mastra tenta baixá-la como URL.
- Os 502 do admin (~2.000 em 30 dias) vêm do próprio app repassando erro dos upstreams (`emissao/tomador`, `emitir-atendimento`, `address`), não do Cloud Run: não afetam o healthz.
- **Memória**: o Cloud Run de prd tem 512 Mi e o uso do container nunca passou de 68% em 30 dias (p99 por hora), mas o Node 24 limita o heap a **~256 MB** (metade do limite do cgroup; o GC trace antes do OOM mostra `Mark-Compact 254 -> 254 MB`). O `Dockerfile` roda `node .output/server/index.mjs` sem `NODE_OPTIONS`. Ou seja, o OOM é do heap do V8, não do container: subir para 1 Gi (heap ~512 MB) ou definir `--max-old-space-size`.
- **Depois do 1 Gi (conferido em 21/12/2026)**: prd roda com 1 Gi desde a revisão de 07/12/2026 20:46 (pipeline!3793). Último OOM em 04/12 21:30; zero `heap out of memory` de 07/12 a 21/12. Nenhum alerta de OOM foi criado no `atendimento-canais-prd` (só existem as métricas de log do ultimateai-webhook), então uma volta do OOM só aparece lendo o log.

## Correção definitiva (pendente)

- Subir o max instances do Cloud Run de prd (ex: 3–4) para não ter ponto único de falha.
- Na importação por agente: tirar o trabalho pesado do event loop (worker thread ou serviço à parte), pôr timeout/abort na chamada do modelo (`abortSignal`) e limite de tokens de saída, e logar o início (arquivo, tamanho, tipo) para identificar o arquivo da próxima vez.
