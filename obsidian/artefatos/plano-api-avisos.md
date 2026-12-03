---
name: plano-api-avisos
description: "Artefato Plano da API de Avisos e Mensagens (PRD-179459): as regras de destinatários do protótipo são OU de E com é/não é (forma normal disjuntiva, sem aninhamento livre); persistência recomendada em JSONB com schemaVersion e colunas derivadas; contrato REST com regras no formato gravado + catálogo de critérios; motor único para consulta e alcance; sequência de MRs e pontos em aberto"
metadata:
  type: reference
tags:
  - artefatos
  - atendimento-zendesk
  - avisos-e-mensagens
link: https://claude.ai/artifact/7mfamWLKVGnosybWnbo3Pe
arquivo: arquivos/plano-api-avisos.html
criado_em: 2026-11-27
atualizado_em: 2026-12-02
html_share: https://html-share.ctbz.com.br/h/zendeskapp-warnings-and-messages
retrato: "atendimento-zendesk f9d76cc9b (master, com !270 e !271) · seção 3 refeita em 30/11/2026 com as fontes implementadas; seção 3.1 (alcance) em 02/12/2026 sobre o master 808adec40 (!283 e !284); seção 9 (atenção: status diferente de Ativa) em 02/12/2026; demais seções são o plano de 27/11/2026"
---

# Plano da API de Avisos e Mensagens

Plano do back-end do Cadastro de Avisos e Mensagens no `atendimento-zendesk` ([[PRD-179459]], sub-task PRD-179410, épico [[PRD-164638]]). Versão enxuta de 27/11/2026, com 8 seções curtas (mais a 3.1, do alcance, e a 9, de atenção, em 02/12/2026):

1. **Rota principal**: `GET /zendeskapps/warnings-and-messages/tickets/:ticketId/avisos`. É a rota central, por decisão do usuário em 27/11/2026. Ela vai do ticket (tabela `tickets`, ou a API do Zendesk se ele ainda não sincronizou) aos dados atuais do cliente e do guardião, avalia as mensagens no ar (em memória, recarregadas quando alguém salva) e ordena pela RN22.
2. **Regras**: OU de E, com é/não é. É a forma do protótipo (`ruleHitsC`/`condHits`): sem aninhamento livre, mas expressa qualquer combinação. São 16 critérios, com um motor único.
3. **Dependências** (refeita em 30/11/2026 com o que foi implementado): um cartão por critério das regras de cliente (14) e de atendente (2), cada um respondendo de onde vêm as opções na tela, de onde e como vem o dado na consulta do ticket e o que conta no alcance. Exemplos: **UF** tem as 27 UFs fixas no catálogo, com a quantidade contada na base do painel; na consulta, sai dos 2 primeiros dígitos do `codMuncipioIbge` do crm-web `dados-cliente`; no alcance, de `cliente_resumo.uf`. **Certificadora** só tem Certisign; na consulta, vem do crm-web `.../dados-cliente/certificado/emissor?cnpj=` (que repassa o `contabilizei-certificados`), chamado só quando alguma mensagem no ar usa o critério, e qualquer resposta diferente de CERTISIGN vale 'sem certificadora'; fica fora da base do alcance. As fontes: tabela `tickets` (Postgres próprio), crm-web e notas-worker (App Engine `contabilizeiapp`), contabilizei-abertura, Zendesk e o `painel_assessor`, carregado do BigQuery pelo `painel-sync`. A API não consulta o BigQuery diretamente. Detalhes em [[fontes-dados-cliente]].
3.1. **Alcance** (02/12/2026): de onde o `POST /alcance` conta cada critério. Não chama o crm-web por cliente (~178 mil por cálculo); conta sobre a cópia no Postgres do painel-assessor, trazida do BigQuery pelo `painel-sync` (grupo `diario`, cron a cada 30 min, recarga depois de 1h de origem parada) e guardada em memória por 10 min. Tabelas: `cliente_resumo` (matriz do painel: plano, CNPJ, regime, UF, escopo só ATIVA), `dim_cnae_cliente` (`operacao_cliente.cnae_empresas`) e `dim_empresa_plataforma` (`dw_contabilizeiapp.Empresa`: cidade IBGE, ramos, natureza e abertura, com `cliente_resumo` de reserva). Processo, planilha de processo e certificadora ficam fora da base. A `dim_empresa_plataforma` só carrega com a flag `APP_MODULES_PAINEL_SYNC_DIM_EMPRESA_PLATAFORMA` (desligada em todos os ambientes em 02/12): até lá, cidade e ramo seguem em `criteriosForaDaBase`. Detalhes em [[avisos-mensagens-alcance-x-exibicao]].
4. **Persistência**: `regras jsonb` (`{schemaVersion, rules:[{conds:[{criterio, op, valores}]}]}`), com as colunas derivadas `criterios[]` e `planos[]` para os filtros, `versao` para concorrência e histórico só de inserção. Tabelas normalizadas e JSON Logic foram descartadas.
5. **Rotas**: consulta por ticket, CRUD de `/mensagens` (sem exclusão, com `PATCH /status` e `/historico`), `/criterios/:id/valores`, `/planilhas` e `/alcance`. Os caminhos são proposta e ainda serão combinados com o PRD-179460. O `GET /criterios` (catálogo servido pela API) foi retirado: a lista dos 16 critérios fica fixa no front.
6. **Alcance e planilha**:
   - O alcance é calculado por `POST /alcance` com debounce de cerca de 300 ms, contando sobre um retrato da base de clientes. Nada é gravado.
   - A planilha é lida e descartada, **sem bucket**. Só o nome do arquivo e os aceitos entram na regra; os recusados voltam com o motivo.
7. **MRs**: 7, com a consulta por ticket em 3º.
8. **Decidido em 27/11/2026**: dados do cliente pela rota `{cnpj}/dados-cliente` do crm-web (sem rota nova), grupos de Publicador e Leitor os de [[instalacao-e-grupos]], e crm-web fora do ar devolve erro tratado (502) de falha ao contatar um serviço consumido. **Em aberto**: certificadora (fonte sem o padrão "SOLUTI"; fora da 1ª entrega, na sub-task PRD-179805), status "Migrada" e o comportamento com cliente em ativação.
9. **Atenção** (02/12/2026): divergência entre o card e a entrega. O aceite da PRD-180583 e o cenário 2 do E2E (PRD-180586) pedem status da empresa diferente de Ativa contado no alcance, mas a base só tem ativas (`cliente_resumo` e `dim_empresa_plataforma` com escopo `todos_ativos`): "Status é Inativa" dá 0 e fica em `criteriosForaDaBase`. Contar inativas exige ampliar o escopo da carga (~308 mil empresas contra ~178 mil ativas). Decisão pendente: ajustar o aceite ou abrir demanda.

O que é RN e o que é proposta: só o alcance tem RN numerada (RN14). Planilha e valores dos critérios vêm de outras seções da especificação (tabela "Critérios disponíveis" e "Considerações"). Os caminhos e formatos das rotas são proposta, inclusive o da consulta.

Atualizar quando os pontos em aberto forem decididos ou se o contrato mudar na conversa com o front.

Relacionado: [[_atendimento-zendesk-indice|atendimento-zendesk]], [[PRD-179459]], [[PRD-179460]], [[PRD-179389]].
