---
name: azion-waf-bloqueia-body
description: "api.contabilizei.com.br passa pelo WAF da Azion: 400 com página HTML 'Azion - Default error page' (Status Code 0) quando o body tem parênteses ou escapes \\u, e em rotas com body em array (ex: contato-service /optouts/batch); como isolar sem gravar e como contornar"
metadata:
  type: reference
tags:
  - apis
  - waf
  - azion
---

# WAF da Azion bloqueando o body (api.contabilizei.com.br)

Visto em 2026-12-09 chamando o contato-service de prd pelo Kong (`https://api.contabilizei.com.br/contato-service`).

- **Sintoma:** `400` com HTML `<title>Azion - Default error page</title>`, "Bad Request", `Status Code 0`, Edge Location e Request ID. Não é a aplicação (ela responde JSON), então nada foi gravado.
- **O que disparou:**
  - parênteses no texto livre do body (ex: `"reason": "... (experts-service) ..."`);
  - acentos enviados como escape `ç` (padrão do `json.dumps` do Python): mandar o JSON em UTF-8 cru (`ensure_ascii=False`) passa;
  - `POST /contato-service/api/v1/optouts/batch` com body em array: bloqueado até com um item mínimo, enquanto `POST /optouts` e `POST /optouts/search` (objeto) passam.
- **Como isolar sem gravar:** repetir a chamada com uma chave que a aplicação recusa (ex: `companyCode` inexistente → 404 JSON). JSON = passou do WAF; HTML = WAF. Remover um campo por vez.
- **Contorno:** texto livre sem parênteses, UTF-8 cru e, no contato-service, a rota individual `POST /api/v1/optouts` em vez do lote. A tela do atendimento-canais-admin chama pelo proxy do servidor (`CONTATO_SERVICE_BASE_URL`); se esse endereço também passar pela Azion, o "Recusar todas" (lote) pode cair no mesmo bloqueio — não conferido.
- **Outra armadilha da mesma sessão:** token entre aspas no `docs/bruno/.env` dá `401 Unauthorized` do Kong (sem o header seria `No API key found in request`). Tirar as aspas.
- **Visto também em `POST /zendesk/api/v1/whatsapp-ativo/messaging` (prd, 2026-12-22):** o texto do template com `Tomador: …, Valor: …` ou `Link: https://…` dá 400; texto sem pontuação passa (suspeita: os dois-pontos, não isolado). Colchetes na `fila` passam. **Isolar sem enviar:** mandar com chave inválida; 401 JSON do Kong = passou da borda. Quem publica direto no Pub/Sub (ex: `experts-nfs`) não passa por aqui.
- **Visto também em `POST`/`PUT /bots-api/ultimate-ai/v1/warning-messages` (prd, 2026-12-23):** parênteses, colchetes e **quebra de linha** no `message` dão 400, cada um sozinho; acento em UTF-8 e `24/12` passam. Em **dev** (`api-dev.contabilizei.com.br`, também na Azion) o mesmo body passa, então o E2E de dev não pega. Rastro: a chamada não aparece no log do Kong nem do load balancer (`contabilizei-prod-01`). Caso completo em [[avisos-chatbot-bots-api]].
- **`POST` sem body também dá 400 (prd, 2026-12-23):** `POST /bots-api/shared/v2/flags-empresas/:cnpj/:flag` vazio volta a página HTML da Azion, mesmo com `Content-Length: 0` ou `Content-Type: application/json`; o mesmo POST com body `{}` passa (401 JSON do Kong, sem chave), e `GET`/`DELETE` sem body passam. É o motivo do "Erro ao adicionar flag" no admin: ver [[api-flags-bots]].
- **POST sem body (prd, 2026-12-23):** `POST /bots-api/shared/v2/flags-empresas/{cnpj}/{flag}` sem body e sem `Content-Type` dá 400 da Azion com qualquer flag; com `Content-Type: application/json` e body `{}` passa. O DELETE sem body passa. É o que quebra o "Adicionar flag" do atendimento-canais-admin (502 na tela).
- **Regra confirmada por DevOps (2026-12-23):** a regra 11 do WAF recusa `POST` sem corpo no host inteiro (com `Content-Type` e sem corpo, aparecem também a 15 e a 16), salvo rota com exceção. Recomendação deles: enviar `{}`.
