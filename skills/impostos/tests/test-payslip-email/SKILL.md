---
name: test-payslip-email
description: Roda (e ensina) a regressão do e-mail de holerite da folha (function-email-holerites -> function-html-to-pdf -> email-service) em DEV e PRD - confere a config implantada (prazo da tentativa < timeout do Cloud Run < ack da sub, limites de PDFs simultâneos, DLQ), publica folhas sintéticas em dev (caminho feliz, folha sem colaborador válido, rajada de PDFs e DLQ) e observa prd só em leitura desde o deploy (504, latência, ERROR por tipo, 5xx do html-to-pdf, folhas enviadas). Use quando o usuário pedir para testar, validar ou fazer regressão do holerite por e-mail, conferir um deploy do experts-functions, ou montar evidência E2E para o Jira.
argument-hint: "[config|dev|prd] [--cases feliz,rajada,dlq] [--desde <deploy ISO UTC>] [jira]"
---

# Regressão do e-mail de holerite

Fluxo, histórico e armadilhas ficam no vault CTBZ: `~/ctbz-vault/obsidian/repositories/experts-functions/` (`observabilidade-holerite.md` para erros e alertas, `e2e-holerite-dev.md` para o E2E e a seção "Plano de regressão" abaixo). **Ler antes de rodar.** O script reaproveita os E2E do vault (`scripts/e2e_holerite_dev.py` e `e2e_holerite_sub_dlq_dev.py`) e espelha as regras de concorrência de `functions/email-holerites/src/services/holerite-sender.service.ts`. Ao mudar essas regras, atualizar o script junto.

```sh
R="python3 -I $HOME/ctbz-vault/skills/impostos/tests/test-payslip-email/scripts/regressao_holerite.py"
```

## Regras invioláveis

- **Só o contato de teste**: as folhas são sintéticas (CNPJ fictício `00000000000191`) e vão só para `glener.pizzolato@contabilizei.com.br` (`CONTATO_TESTE`, fixo no script). Nunca publicar com outro destinatário.
- **Prd é só leitura**: em prd, rodar apenas `config` e `prd`. Nunca publicar no `functions.email-holerites` de prd, nem fazer pull ou ack na `function-email-holerites-sub` ou na DLQ de prd.
- **Um caso por vez em dev**: as checagens contam as requisições da janela do teste. Rodar dois casos ou duas regressões ao mesmo tempo gera falso FALHA.

## Plano de regressão

| # | Caso | Ambiente | Comando | O que valida |
|---|---|---|---|---|
| C1 | Config implantada | dev e prd | `$R config --env dev\|prd` | Revisão pronta e build igual nas duas functions. `HOLERITE_DEADLINE_MS` < `timeout_seconds` < ack da sub. Limites de PDF configurados, timeout por PDF menor que o prazo e DLQ com 10 tentativas. |
| D1 | Caminho feliz | dev | `$R dev --cases feliz` | Log com `emailId`, `email_replications` (template, remetente, assunto, variáveis, opt-out) e um PDF por colaborador válido no bucket, com o conteúdo certo. Também o e-mail renderizado e o status do envio (`FAILED` 421 é esperado em dev). |
| D2 | Folha sem colaborador válido | dev | junto do D1 | Nenhum envio. |
| D3 | Rajada de PDFs | dev, **só com aval** | `$R dev --cases rajada --employees N --permitir-oom-dev` | Uma entrega (202), sem ERROR, latência abaixo do prazo e um anexo por colaborador. O html-to-pdf nunca recebe mais chamadas juntas do que a concorrência calculada: 3 até 15 colaboradores, crescendo até 10. |
| D4 | Falha permanente vai para a DLQ | dev | `$R dev --cases dlq` (~10 min) | 10 tentativas rápidas, mensagem na `functions.email-holerites.dlq-sub` e nenhum envio. |
| P1 | Saúde desde o deploy | prd | `$R prd --desde <deploy>` | Nenhum 504 e nenhuma requisição perto do timeout, tentativas até o prazo (+30 s de envio), ERROR por tipo (PDF, prazo, email-service), html-to-pdf sem 5xx e folhas enviadas. |
| U | Unidade | repo | `npx vitest run functions/email-holerites` | Timeout e retry por PDF, concorrência e teto, prazo e reserva de envio, `Topic` por publish e status do push. Os casos de prazo estourado que dev não reproduz ficam cobertos aqui. |

## Passos

1. Ler as notas do vault. Conferir com o usuário qual versão subiu e quando (o `--desde` do P1 é o horário do deploy de prd, em UTC).
2. Pré-requisitos: `gcloud` autenticado (Pub/Sub e Logging de `contabilizei-experts-dev`/`-prd`, Storage do `ctbz-email-service-dev-storage`), `pdftotext` e, para o D1, o proxy `sql_atendimento_dev` de pé (regras de proxy do CLAUDE.md: subir só o necessário e derrubar ao final).
3. `$R config --env dev` e `$R config --env prd`.
4. Em dev: `$R dev` (caso feliz; `dlq` quando o pedido cobrir falha permanente). A rajada (D3) **derruba o html-to-pdf de dev** (abaixo): só rodar com o aval do usuário e avisando o time, nunca por padrão. Cada `FALHA` deve ser investigada nos logs do `function-email-holerites` e do `function-html-to-pdf` da janela antes de concluir, porque dev tem limitações próprias (abaixo).
5. Em prd: `$R prd --desde <deploy>`. Sem tráfego desde o deploy, o P1 não prova nada: dizer isso e repetir depois da próxima liberação de folha.
6. Evidências: os `report.md` de cada execução ficam em `~/Downloads/skills/test-payslip-email/<cmd>-<run>/`, junto com os PDFs, o `email.html` e o `email.png` do D1. Se o usuário pedir, documentar no Jira: a sub-task de testes do card (tipo `Qualidade e Testes`, Envolvimento `Testes -> E2E`, regras do CLAUDE.md), com uma tabela por caso, os achados e os links.
7. Registrar a execução em "Execuções" de `e2e-holerite-dev.md` no vault.

## Limitações de dev (não são regressão)

- O `function-html-to-pdf` de dev tem `max_instances=1`, `container_concurrency=100` e 512 Mi: **3 ou mais PDFs ao mesmo tempo estouram a memória** (o Chromium de cada requisição roda na mesma instância). A frente do Cloud Run responde **429** e o código não repete 4xx, então a tentativa falha e o Pub/Sub reentrega. Em prd (`container_concurrency=1`, até 100 instâncias), cada PDF tem a sua instância: não houve 429 nos 30 dias até 2026-12-01. Em dev, o D3 confirma o pico de chamadas (3, e não N), mas o envio só sai com folhas de até 2 colaboradores válidos. Pior: em 2026-12-01 a rajada de 12 deixou a instância travada depois do OOM, e o html-to-pdf de dev passou a responder **504 em 120 s a qualquer chamada**, mesmo com 1 PDF. Ela só volta quando a instância é reciclada (sem tráfego por ~15 min, ou uma revisão nova, que o usuário não tem permissão de criar: falta `artifactregistry.repositories.downloadArtifacts` no `contabilizei-tools-production`). Por isso o D3 exige `--permitir-oom-dev`.
- O SMTP de dev recusa o domínio com 421: o envio termina `FAILED`. A entrega na caixa de entrada é validada em prd.
- O prazo da tentativa (480 s) e a reserva de envio não são reproduzidos em dev sem deixar o html-to-pdf lento; a cobertura é a dos testes de unidade.
