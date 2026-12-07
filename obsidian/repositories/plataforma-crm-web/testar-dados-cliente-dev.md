---
name: testar-dados-cliente-dev
description: "Como testar em dev a rota {cnpj}/dados-cliente do crm-web (dev-03): firewall do App Engine, chamada pelo atendimento-zendesk, lentidão pela contaBancaria do movimentacao-hlg e massa de empresas de migração"
metadata:
  type: reference
tags:
  - plataforma-crm-web
  - tests
  - dados-cliente
criado_em: 2026-12-04
---

# Testar a rota dados-cliente em dev (dev-03)

Rota `GET /crm/rest/auth/atendimento/{cnpj}/dados-cliente` (`CrmJersey.consultaDadosCliente`), consumida pelo atendimento-zendesk (`DadosClienteAtendimentoService`, Avisos e Mensagens) com `auth_token` de servidor (`APP_SERVICES_PLATAFORMA_CRM_WEB_TOKEN`) e URL `https://crm-web-dot-contabilizeiapp-dev-03.appspot.com/crm/rest`.

## Chamada direta da máquina

- **403 em HTML** = firewall do App Engine (`contabilizeiapp-dev-03`). Conferir na hora, sem esperar propagação: `gcloud app firewall-rules test-ip <ip> --project contabilizeiapp-dev-03` (e `firewall-rules list`). Em 04/12/2026 duas liberações pelo libera-meu-ip não criaram regra nenhuma no dev-03 (motivo não descoberto); o usuário tem leitura das regras, mas não `appengine.services.list`.

## Pelo atendimento-zendesk (sem firewall)

- A consulta por ticket do Avisos e Mensagens chama o crm-web de dentro do GKE: harness em [[testes-e2e-avisos-mensagens]].
- **A rota leva de 30 s a 90 s em dev** e o atendimento-zendesk desiste em 3 s (502 `falha_servico_consumido`, log `Status: N/A`). A causa é `consultarContasAtivasPorEmpresaDTO` → `ContaBancariaDAO` chamando `https://api-gateway-dev.contabilizei.com/movimentacao-hlg/rest/dao/contaBancaria/...`, que responde **504** depois de muito tempo (log `CRM_CONSULTA_CONTAS_ATIVAS - ALERT ... código 504`). Fora disso a rota responde em ~1 s. Enquanto o movimentacao-hlg estiver assim, a exibição em dev não fecha.
- Seguir uma chamada no crm-web: `gcloud logging read 'resource.type="gae_app" trace:"<trace>"' --project contabilizeiapp-dev-03`; o início é `CRM_DADOS_CLIENTE_START`. A versão no ar aparece em `resource.labels.version_id` (`5-0-<versao>-<sha>-dev`), útil para conferir se o deploy tem o commit testado.

## Armadilha de segurança

- O filtro server-to-server do crm-web (back-core) loga em INFO `Server to server AUTH_TOKEN = <token>` em toda chamada: o token de servidor fica em texto puro no Cloud Logging de dev (visto em 04/12/2026). Não copiar esse valor para notas ou respostas.

## Massa de migração (dev-03, 04/12/2026)

- Só há 2 `ProcessoMigracao` no Datastore do dev-03 (leitura pela REST API `runQuery` com `gcloud auth print-access-token`; `ORDER BY __key__ DESC` exige índice, sem ordenação funciona): `5684573476093952` (CNPJ 11124994000174, sem ticket em dev) e `5765319146471424` (CNPJ 50813511000109, tickets 22183 e 22157), ambos `MIGRACAO` em `EMISSAO_CERTIFICADO_DIGITAL`. Nenhum `CONCLUIDO`. `Empresa.idProcesso` aponta para eles.
