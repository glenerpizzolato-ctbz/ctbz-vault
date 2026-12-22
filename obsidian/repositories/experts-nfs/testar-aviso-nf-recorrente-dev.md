---
name: testar-aviso-nf-recorrente-dev
description: "Como testar o aviso de NF recorrente por WhatsApp em dev sem deploy: a pipeline de MR não gera imagem (deploy-dev de MR sempre falha), então rodar a branch local ligada ao banco e Pub/Sub de dev, com proxy que troca o telefone da empresa"
metadata:
  type: reference
tags:
  - experts-nfs
  - whatsapp-ativo
  - testes
atualizado_em: 2026-12-22
---

# Testar o aviso de NF recorrente em dev

Feito no E2E do [[PRD-184038]] (evidências na sub-task PRD-184174).

## `deploy-dev` de MR falha

A pipeline de MR não tem o `build-push-container` (só a da `master` tem). O `deploy-dev` aplica o Terraform com a imagem `experts-nfs:` sem tag e falha com `must be a container image path`. O serviço de dev continua na versão anterior. Para testar uma branch, rodar localmente.

## Rodar a branch contra dev

1. Proxies `sql_exp_dev` (5435) e `sql_crm_dev` (5434).
2. `npm run build:app` e `node dist/index.js` com `ENV=dev`, `PORT`, `DATABASE_URL` de dev (porta 5435), `GCLOUD_PROJECT=contabilizei-experts-dev`, `CRM_PROJECT_ID=contabilizei-crm-dev` e `REDIS_HOST=localhost`. O Pub/Sub usa o ADC.
3. `PLATAFORMA_CTBZ_BASE_URL` apontando para um proxy local, que repassa só o `GET /rest/empresa/auth/getByCnpj` dos CNPJs da massa para `https://api-dev.contabilizei.com.br/contabilizeiapp-dev-02` (o appspot dá 403 sem VPN) e troca `telefonePrincipal.numero` pelo telefone de teste. ⚠️ Sem isso o WhatsApp vai para o telefone real da empresa.
4. Massa: `nota_recorrente` (`notify_whatsapp = true`, `status = CANCELED` para o scheduler não a pegar, `last_execution_at` de hoje no aviso do dia e nulo na forçada) e `nota_fiscal` `EMITIDA`, com `metadata` como **string** JSON dentro do jsonb (`{"recorrenteID": …}`; na forçada, também `"origem": "FORCADA"`).
5. `POST /v1/worker/notas-recorrentes/ack` com a linha da nota em `message.data` (base64).
6. Conferir em `mensagem_ativa` e `mensagem_ativa_status` (`autor = 'experts-nfs'`) e em `GET bots/whatsapp/mensagem/ativa?fluxo=ESPECIAIS|EXPERTS`. No fim, apagar a massa.

## Massa e armadilhas

- BP: `51596322000186` (AVANCADO). Experts: `12996446000105` (EXPERT_ESSENCIAL). A `69296550000104` existe no dev-02, mas o worker de envio volta `empresa nao encontrada`.
- O opt-out do telefone de teste vale para o endereço (escopo `ADDRESS`), não só para a empresa: desligar o `TRANSACTIONAL`, esperar 5 min de cache e restaurar ([[testar-optout-whatsapp-ativo-dev]]).
- O `experts-nfs` publica direto no tópico, sem `docTipo`/`docValor`: o ativo fica sem CNPJ e o bot não recebe a tag `cnpj:` (0 de 1.939 em prd, 120 dias até 2026-12-22).
