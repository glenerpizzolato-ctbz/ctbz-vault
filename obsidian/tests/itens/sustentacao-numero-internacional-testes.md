---
name: sustentacao-numero-internacional-testes
description: "Testes e2e do PRD-182943 em dev: aba Sustentação, Caso 1 (número internacional) cenário a cenário, auditoria com metadados em Configurações › Auditoria e a ficha de opt-out sem o painel; massa de teste, acesso pelo admin-dev-02 e resultados"
metadata:
  type: reference
tags:
  - tests
  - sustentacao
  - telefone-internacional
  - auditoria
dominio:
  - atendimento
repositorios:
  - atendimento-canais-admin
ambiente: dev
atualizado_em: 2026-12-16
prd: "[[PRD-182943]]"
jira_testes: PRD-183063
---

# Testes: Sustentação, Caso 1 número internacional (PRD-182943)

Fluxo e regras: [[sustentacao-casos-numero-internacional]]. Evidências cenário a cenário em comentários do PRD-183063 (checklist na descrição).

## Como acessar dev

- Pela casca do admin de dev: `https://admin-dev-02.ctbz.com.br/api/atendimento-canais/<rota>` (login Keycloak `entrar-dev`). A URL do Cloud Run direto responde 302 para o `admin.ctbz.com.br` de prd, porque a página exige o Bearer que só a casca injeta.
- O deploy de dev do MR é sobrescrito por qualquer pipeline de master (o `cloudrun-deploy-dev` de master roda sozinho): conferir a revisão (`gcloud run revisions list --service atendimento-canais-admin-dev --project atendimento-canais-dev --region us-central1`) antes de testar.

## Massa (dev)

| Uso | Dado |
|---|---|
| CNPJ inexistente no experts-nfs | `53620569000116` (404) |
| Empresa elegível (caminho feliz) | `30517507000188` MATHEUS GEORGE FERNANDES POLIZEL |
| Empresa elegível para o conflito | `41637090000103` 10XSS TECNOLOGIA |
| Empresa inelegível | `12996446000105` (`CERTIFICADO_VENCIDO`) |
| Ticket existente no Zendesk sandbox | `#26744` ("Ticket teste"), só lido |
| Ticket inexistente | `#99999999` |

Elegibilidade conferida direto no experts-nfs de dev: `curl -H "Authorization: Bearer $(gcloud auth print-identity-token)" https://experts-nfs-416872398669.us-central1.run.app/v3/empresa/<cnpj>/elegibilidade`. Vínculos em `flags_telefone_internacional` (`dev_crm_atendimento_zendesk`). Ticket de sandbox recente: `select id, subject from tickets where status in ('open','new') order by created_at desc` no mesmo banco.

## Resultados

Rodada de 2026-12-16 em dev, revisão `atendimento-canais-admin-dev-00329-4ts` (master após o merge do !280).

| # | Cenário | Resultado |
|---|---|---|
| 1 | Navegação | ✅ Sustentação abre direto, sem dropdown; Sustentação (Interno) com as telas antigas |
| 2 | Tutorial | ✅ Início (2 passos) e etapa Encontrar (4 passos) abrem sozinhos na 1ª visita; chaves `sustentacao-casos.tutorial.inicio` e `…numero-internacional.etapa<n>` no localStorage (limpar para retestar) |
| 3 | CNPJ não encontrado | ✅ `53620569000116`: Bloqueia + "Pare aqui: só orientar", sem Continuar |
| 4 | Número +55 | ✅ `30517507000188` + `+5511987654321`: Bloqueia, orienta cadastrar na ficha do contato e no usuário Zendesk |
| 7 | Inelegível | ❌ bloqueado: toast "Não foi possível consultar a plataforma"; Kong de dev devolve 401 sem consumer para a `ATENDIMENTO_ZENDESK_API_KEY` do Cloud Run (também no `login-guardiao`, que volta 401 desde pelo menos 2026-12-09 no log do Kong: problema antigo da chave, não desta feature); e o `/find` usava `/zendesk/bots/...` sem `/api/v1` (corrigido no !282) |

| 12 | Opt-out sem painel | ✅ ficha de `30517507000188` sem nenhum "internacional" |

| 10/11 | Exibição da auditoria | ➖ registros ok (`AUD-E2E00001`) e bloqueado gravados no Firestore de dev pela própria `auditarNumeroInternacional` (arquivo vitest temporário com `new Firestore({projectId:'atendimento-canais-dev', databaseId:'canais-admin'})` + ADC); tela mostra metadados, alteração, envolvido e busca por metadado. Com linha expandida a tabela passa da largura do card |

Após o !282 (revisão 00331) o caminho ficou certo, mas a chave de dev segue com 401. Cenários 5, 6, 8, 9 e o fluxo de gravação pela tela continuam bloqueados.

## Armadilhas

- Para ver as chamadas do admin ao atendimento-zendesk em dev, filtrar o log do Kong (`--project contabilizei-dev-01`, `jsonPayload.request:"flags/tel-internacional"`): `consumer` vazio com 401 é chave do serviço inválida.
- O log do `atendimento-zendesk-dev` grava o `x-ctbz-api-gateway-token` em claro nos erros do axios (ex.: chamada ao ticketing-service): não copiar linhas desse log para cards ou chats.

## Limpeza

- Remover da `flags_telefone_internacional` de dev os números incluídos no teste.

## Rodada em prd (2026-12-16)

Feita com aval do Glener, usando os dados dele: CNPJs 51596322000186 e 12996446000105 (os dois elegíveis em prd), ticket #30734156 (de hoje, achado em `tickets` do `prd_crm_atendimento_zendesk`) e o número fictício +447700900123. Em prd a integração com o atendimento-zendesk funciona.

- ✅ 8 (ticket inexistente bloqueia) e ✅ 11 (auditoria do bloqueado, com "Por que não foi feito: ticket inexistente").
- ❌ 9: o `POST /flags/tel-internacional` do atendimento-zendesk responde **400 "telefone inválido"** para o +447700900123. O `create` exige `parsePhoneNumber(tel).isValid()`, e as faixas de ficção (Ofcom 07700 900xxx) dão `isValid() = false` (país `undefined`). Para testar a inclusão é preciso um número que a libphonenumber considere válido.
- Defeitos do admin achados: a análise só confere o formato E.164 e aprova esse número; e o toast mostra "Atendimento-zendesk respondeu 400" em vez de "telefone inválido".
- Proxy `sql_crm_prd` (5444) subido e derrubado na rodada.

### Fechamento (2026-12-16)

- Com o número de exemplo de Portugal da `libphonenumber-js` (`+351912345678`, de `getExampleNumber('PT', examples)`, válido e sem dono conhecido) passaram em prd os cenários 9 (AUD-1FEC91BB), 10, 5 e 6. Receita para o próximo teste de inclusão: usar um número de exemplo da biblioteca e conferir antes que ele não existe em `flags_telefone_internacional`.
- Depois do teste, o vínculo foi removido por `prd_crm_atendimento_zendesk_rw`, em transação com conferência (1 linha). Os registros de auditoria ficam como histórico.
- O cenário 7 (inelegível) ficou como extra e não foi testado, por decisão do Glener.
- PRD-183063 tem todos os cenários marcados, e a PRD-183062 foi para Ready for Release.
