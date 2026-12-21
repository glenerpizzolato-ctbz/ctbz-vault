---
name: ultimate-condicao-varios-valores-num-campo
description: "Armadilha no dialogue builder da Ultimate: vários valores digitados num só campo da condição (separados por vírgula) viram um valor único e a condição nunca casa, caindo no default (API Fallback)"
metadata:
  type: reference
tags:
  - ultimate
  - armadilha
---

# Condição com vários valores num só campo

**Sintoma**: o cliente clica no botão do ativo e o bot responde "Sistema temporariamente indisponível. Por favor, tente novamente em alguns minutos.", que é o reply `End Msg | API Fallback Unlogged - Wpp Shared [C]` (`673f69d6a4be2ceb8cc37278`). As integrações da conversa aparecem todas como `Success`, e o `ultimateai-webhook` não recebe nenhum evento de erro.

**Causa**: na condição, os nomes foram digitados juntos num só valor, separados por vírgula. O bot salva isso como uma string única, por exemplo `["experts_empacotamento_guias_impostosb, empacotamento_guias_experts_sn_default_v3"]`. Com `stringIncludes`, o nome do template da sessão nunca contém essa string inteira. Nenhum ramo casa e a conversa cai no `*`, que leva ao fallback.

**Correção**: cadastrar cada valor como um item próprio da lista, igual às outras condições do mesmo nó (ex: `in[exp_guias_diag_fatur_01|exp_guias_diag_faixa_nac_01|…]`). Outra opção é usar um termo comum aos dois nomes no `stringIncludes`.

**Caso real (2026-12-21, PRD-183948)**: no reply `Wpp Exp | Outbound Especiais Jump v16 | 183940 from 170836` do bot `[prod] ctbz wpp main`, o nó de condição `templateAtivoEspecialJump` recebeu o v3 assim, e o aviso de guias com o v3 caiu no fallback. A v15 tinha só `["experts_empacotamento_guias_impostosb"]`.

**Como achar**: abrir o log da conversa ([[logs-conversa-ultimate]]). Se depois de `[ADD TAGS] Flags Empresas V2` vier direto a mensagem de fallback, a condição não casou. Para ler os valores da condição, usar a API de leitura do dashboard ([[dashboard-read-api]]): `getReply` no reply do pointer, nó `type: condition`, campo `conditionData.conditions[].values`.
