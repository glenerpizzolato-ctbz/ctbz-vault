---
name: metadados-whatsapp-hubspot
description: "Chaves que o MetadadosGuiaFactory manda em metadados do WhatsApp (evento whatsapp_ativo do HubSpot): grupo, guias e parcelas, formatos e quando cada uma fica ausente"
metadata:
  type: reference
tags:
  - microsservico-agrupamento-guias
  - hubspot
  - whatsapp
repositorio: microsservico-agrupamento-guias
atualizado_em: 2026-12-02
---

# Metadados do WhatsApp (evento `whatsapp_ativo` do HubSpot)

O `MetadadosGuiaFactory.from(grupoGuia)` (`integrations/`) monta o `Map<String, String>` que vai em `metadados` no WhatsApp do agrupamento (Experts e BP LP) e vira property do evento `whatsapp_ativo` no HubSpot. O contrato fica no atendimento-zendesk (`docs/hubspot/README.md` e `evento-whatsapp-ativo.json`): o HubSpot descarta em silêncio chave não declarada no evento, então chave nova exige declarar a property antes (ou junto) do deploy.

Regras (a partir do PRD-176511, branch `feat/PRD-176511`):

- **Grupo**: `id_grupo_guia`, `competencia`, `vencimento` (AAAA-MM-DD em America/Sao_Paulo, o menor entre guias e parcelas), sempre que o grupo tem algum documento.
- **Guias**: `ids_guia`, `quantidade_guias`, `valor_total` (soma do `valorPrincipal`), `tipos_imposto` (nome do enum `Imposto`), só com as guias; ausentes num grupo só de parcelas. O experts-service usa as mesmas chaves na guia avulsa, então o significado não pode mudar.
- **Parcelas**: `ids_parcela` (`idParcela`), `quantidade_parcelas`, `valor_total_parcelas` (soma do `valor`, nulo conta zero), `tipos_parcelamento` (só nomes conhecidos de `TipoParcelamento`; sem nenhum, a chave fica ausente); ausentes quando o grupo não tem parcela.
- Listas cercadas por `;` (`;42;43;`): property de evento só filtra com `contains`, que casaria por substring numa lista com vírgula. Valores com 2 casas, ponto decimal, sem separador de milhar.
- Grupo sem documento algum: mapa vazio.

Envelope (`WhatsAppRequestDTO`, montado em `WhatsAppRequestServiceImpl` para Experts e `WhatsAppRequestBpLpServiceImpl` para BP LP): `destino` `+55<celular>`, `template` (`experts_empacotamento_guias_impostosb` ou template de diagnóstico; BP LP `bpm_empacotamento_guias_impostos`), `integracao: EXPERTS`, `squad: squad-engenharia-canais`, `autor: microsservico-agrupamento-guias`, `docTipo: cnpj`/`docValor`, `fila` (`Assessores/Hubs [WHATSAPP]` ou `AIDA Geral [WhatsApp] [BP]`), `tipo: INDIVIDUAL`, `categoria: JUMP`, `componentes` (BODY, com o nome do responsável só nos templates de diagnóstico), `debounceToBusinessHour: true`, `validadeEmMinutos: 4320`, `optoutPurpose: TAX` e `metadados` = `dataEnfileamento` + o mapa da factory. `dataEnfileamento` não está na whitelist `METADADOS_NA_WHITELIST` do `evento-hubspot.service.ts` do atendimento-zendesk, então não vira property (fica só em `mensagem_ativa.metadados`).

Diagnóstico de aumento de imposto: nenhum dado do diagnóstico vai em `metadados` (nem motivo, nem `diagnosticoAumentoImpostoId`, nem valores). O motivo só chega ao HubSpot indiretamente, pela property `template`: no Experts, o `resolveTemplate` troca o template do agrupamento por `exp_guias_diag_*_01` (ex: `exp_guias_diag_fatur_01` = AUMENTO_FATURAMENTO), mantendo os metadados das guias. O `diagnosticoAumentoImpostoId` fica só no `controle_notificacao`. O BP LP do agrupamento não olha diagnóstico; o diagnóstico BP é um disparo separado (`NotificacaoDiagnosticoBpServiceImpl`, integração AVISOS, templates de `TemplateWhatsAppBp`), com `metadados` só com `dataEnfileamento`, então vira evento sem nenhuma chave de guia.

Antes do PRD-176440 (MR !100), um grupo com parcela quebrava o WhatsApp (`requireNotNull(controleGuia)` → FALHA / ERRO_DESCONHECIDO).

Jira: na sub-task de Desenvolvimento, a transição de To-do para Building se chama `Started` (id 61) e a de Building para Pull Request, `Gerar Pull Request` (id 331).
