---
name: rodar-e-testar-aida-back
description: "Como rodar o aida-back localmente e testar o concierge/copilot: uv + Python 3.12, gcloud ADC, .env, subir_local.py, Redis sem senha, testes unitários (resultado real de 2026-12-14: 3131 passed no módulo concierge), ruff, chamadas locais com Bruno e como testar cada fluxo (Default/ADK, copilot Experts legado e canais-adk, envio automático)"
metadata:
  type: reference
tags:
  - aida-back
  - rodar-localmente
  - testes
  - concierge
  - copilot
repositorio: aida-back
retrato: "master 04406c225, 2026-12-14"
atualizado_em: 2026-12-14
---

# Rodar e testar o aida-back

Retrato da master `04406c225` (2026-12-14). Fluxos em [[concierge-e-copilot-aida-back]].

## Pré-requisitos

- Repositório no GitLab: `git clone git@gitlab.com:ctbz/inteligencia-artificial/atendimento/aida-back.git`. O clone antigo em `~/repositories/aida-back` aponta para o Bitbucket (`origin`) e tem o remote `gitlab`; para atualizar sem reclonar: `git -C ~/repositories/aida-back fetch gitlab` e trabalhar sobre `gitlab/master` (ou trocar o `origin`).
- **Python 3.12** (o `uv.lock` fixa `lxml 4.9.3`, sem wheel no 3.13) e **uv** (não há mais `requirements.txt` nem poetry).
- `gcloud auth application-default login` com projeto `aida-stg` (Firestore, Cloud Tasks, Storage e Vertex de dev).
- `.env` na raiz (gitignored, **não existe `.env.example`**): variáveis lidas por `os.getenv` em `contabilizeiai/config/config.py` e nos clients; valores no Passbolt/time de IA. Para o concierge: `ENV=local`, `PROJECT=aida-stg`, `FIRESTORE_DATABASE`, `PROJECT_CRM`, `REDIS_HOST`, `ZENDESK_URL`, `CONFIG_CAT_SDK`, `OPENAI_API_KEY` e demais chaves de LLM, `CANAIS_ADK_URL` (dev: canais-adk-dev), `CONTADOR_INTELIGENTE_HOST`. Credencial de service account opcional em `resources/` (pedir ao time).
- `ffmpeg` só para transcrição de áudio.

## Comandos

```bash
uv venv --python 3.12
uv sync --extra dev                 # runtime + pytest, ruff, ty, pre-commit (não usar --all-extras)

# Redis local SEM senha (o docker-compose.yml sobe com requirepass e dá NOAUTH)
docker run -d --name aida-redis-local redis:alpine
export REDIS_HOST_LOCAL=$(docker inspect aida-redis-local --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}')

python3 subir_local.py              # gunicorn em 127.0.0.1:5000, timeout 240, lê o .env em Python
# health: curl localhost:5000/health

make test                           # pytest -n 4 sem coverage (a suíte inteira leva minutos)
make test PYTEST_ARGS="tests/services/concierge"
ruff check . && ruff format --check .
make sonar-local                    # prévia do quality gate do Sonar no código novo
```

- Não usar `source .env`: há tokens com `(`, `{`, `~` que quebram o shell e ecoam o segredo. O `subir_local.py` aceita `REDIS_HOST_LOCAL` e `CONTADOR_INTELIGENTE_HOST_LOCAL` (para apontar a um contador-inteligente local).
- Com `ENV=local` e sem `K_SERVICE`, os middlewares de autenticação ficam desligados: dá para chamar `/auth/...` e `/supervisor/...` sem token (`eh_ambiente_local`, `docs/autenticacao.md`).
- O `pytest.ini` traz coverage com 5 relatórios e `-rA`; rodado direto fica lento e escreve `coverage/`. Usar `make test` ou `-o addopts=""` / `--no-cov`.

## Resultado real (2026-12-14)

Snapshot da master `04406c225`, venv criado com `uv sync --frozen --extra dev --python 3.12 --no-install-project` (tudo do lock instalou sem erro):

```bash
python -I -m pytest -o addopts="" -p no:cacheprovider -q -n 8 tests/services/concierge tests/apis/*concierge*
```

- `tests/services/concierge` + `tests/apis/*concierge*`: **3131 passed, 4 skipped em 30 s**, sem serviço externo (o `tests/conftest.py` troca Firestore, BigQuery, Datastore, Storage, Redis, ConfigCat e o identity token do Google por mocks).
- Recorte só do copilot/estratégias (`strategies/`, `automatic_sending/`, `test_canais_adk_mode`, `test_sugestao_copilot`, `test_concierge_enfileirador_service`, `test_concierge_saudacao_experts_service`, `test_concierge_strategy`, `test_canais_agent_service`, `test_expert_ativacao_precheck`): **636 passed, 1 skipped em 15 s** (skip: roteamento de emissão de NF por `group_id`, desligado de propósito).
- `ruff check` em `services/concierge` e `apis/concierge_api.py`: sem achados; `ruff format --check`: 52 arquivos já formatados.

Testes que valem para cada parte: `tests/services/concierge/strategies/test_strategy_picker.py` (escolha da estratégia), `strategies/adk/test_strategy_picker_adk.py` (ativação, Bank, emissão de NF, `adk_mode`), `test_copilot_experts.py` e `test_copilot_experts_canais_adk.py`, `automatic_sending/test_*.py`, `test_canais_adk_mode.py`, `test_expert_ativacao_precheck.py`.

## Chamar o concierge localmente

Coleção Bruno do repo em `docs/bruno` (pasta `concierge`: `simulate`, `simulate async`, `send-message`, `send-automatic-copilot-response` e cenários, `add-agent`, `get ai-flag`, `copy message`, `score-conversation`, `post-processing`). A `~/repositories/experts-bruno/aida-back` só tem `add-agent` e aponta para `run.app` de stg/prd, que não responde de fora da VPC.

Simulação (Default/ADK, síncrona no local):

```bash
curl -s localhost:5000/auth/concierge/simulate/chat -H 'Content-Type: application/json' -d '{
  "cnpj": "<cnpj de teste>",
  "trecho_conversa": "Cliente: quero solicitar recálculo dos impostos atrasados",
  "email": "<email do guardião>", "name": "Fulano", "client_name": "whatsapp:+55...",
  "user_agent": "", "ip": "", "ai_mode": "copilot", "group_id": "<id da fila>"
}'
curl -s localhost:5000/auth/concierge/simulate/chat/<request_id>   # resultado salvo em concierge_requests
```

`ai_flag` de teste (Firestore do aida-stg): `POST /auth/concierge/flag {"email": "...", "tipo": "copilot", "supervisionado": true, "resposta_automatica": true}`; `GET /auth/concierge/flag?email=...`.

## Como testar cada fluxo

| Fluxo | Como exercitar | O que olhar |
| --- | --- | --- |
| Default (Jarvis) | `simulate/chat` com CNPJ fora das flags `adk_mode`/`fila_bank`/`emissao_notas_adk_mode` | log `Concierge Default`, doc em `concierge_requests` |
| ADK (contador-inteligente) | `simulate/chat` com CNPJ no segmento `adk_mode` (ConfigCat de dev) ou conversa de emissão/cancelamento de NF com `emissao_notas_adk_mode`; precisa do `CONTADOR_INTELIGENTE_HOST` de dev ou de um contador local | logs `Concierge ADK`, `[ADK-EMISSOR-NF-ROUTING]`, `adk_mode` no `zendesk_controle_ticket` |
| Copilot Experts legado | **não dá pelo simulador** (sem ticket = nunca Experts). Ticket real no Zendesk de dev, empresa Experts, atribuído a um usuário com `ai_flag` copilot, `canais_adk_mode` desligado; mandar mensagem como cliente (ou `POST /auth/concierge/reprocessar {"ticket_id"}`) | log `Concierge Copilot Experts`, docs `AIDA/<ticket>` e `concierge_sugestoes/<ticket>` no Firestore do CRM de dev, tela do `zendeskapp-concierge` |
| Copilot Experts canais-adk | igual ao anterior com `canais_adk_mode` ON para o CNPJ/assessor no ConfigCat de dev (o `canais_adk_mode` aceito pelo `/supervisor/simulate-chat/start` não adianta: sem ticket o picker nunca escolhe Experts) | log `Concierge Copilot Experts Canais ADK`, chamadas a `CANAIS_ADK_URL/v2/agents/copilot` |
| Envio automático | `ai_flag` do assessor com `resposta_automatica: true` e debounce do tema em `concierge_automatic_sending_debounce`; no canais-adk, `disparo_automatico_canais_adk_endpoint_habilitado` ON | `automatic_sending` no doc AIDA, tasks na fila `aida-autopilot`; disparo isolado de uma parte: Bruno `send-automatic-copilot-response` |
| Unidade | `make test PYTEST_ARGS="tests/services/concierge"` | ver resultado acima |

Em local, o `/supervisor/async/simulate-chat` roda o concierge na própria requisição (`is_local_env`); em dev/prd ele vira Cloud Task na fila `aida-simulador`.

## Armadilhas

- O `config.py` lê as variáveis **no import**, antes do `load_dotenv()` do `app.py`: subir com `flask run` sem o `.env` no ambiente quebra.
- Redis local com senha dá `NOAUTH` e a requisição pendura por minutos; o Redis de stg/prd fica na VPC.
- `python -I` ignora `PYTHONDONTWRITEBYTECODE`: o pytest escreve `__pycache__` no checkout.
- Ambiente de dev do aida-back é `aida-back-dev` no projeto `aida-stg` (não há `aida-back-stg` recebendo deploy pela pipeline nova); ele conversa com o `contador-inteligente-dev` e o `canais-adk-dev`.

Relacionadas: [[_aida-back-indice|aida-back]], [[concierge-e-copilot-aida-back]].
