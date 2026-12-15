---
name: farol-mudar-status-achado
description: "Como contestar ou fechar um achado no Farol Trinity (farol.ctbz.com.br): aba Linha do tempo do achado, formulário Mudar status (Falso positivo, Risco aceito, Duplicado…) com justificativa, botões Comentar e Registrar evidência"
metadata:
  type: reference
tags:
  - seguranca
  - farol
---

# Farol: contestar ou fechar um achado

Conferido em 2026-12-10 no achado `fd:0850b259…` (BOLA do microsservico-agrupamento-guias), pelo Chrome logado no SSO.

- Abrir o achado pelo link `…/#/painel?...&item=fd:<hash>` e ir na aba **Linha do tempo**.
- **Mudar status**: o select "Novo estado" tem `Em triagem`, `Em correção`, `Resolvido`, `Risco aceito`, `Falso positivo`, `Duplicado`, `Novo`, mais o campo "Justificativa" (obrigatório para reabrir um achado fechado) e o botão **Aplicar**. O dono do achado pede a mudança por ali; ela vira um **pedido de aprovação** (o time de Segurança é notificado e o autor não aprova o próprio pedido). No BOLA do agrupamento-guias (2026-12-10), o falso positivo foi aprovado em menos de um minuto.
- Abaixo do formulário: **Registrar teste/evidência (opcional)**, **Ajustar severidade/prioridade**, **Comentar** e **Atribuir**. O histórico (atribuição, comentários, mudanças) aparece na mesma aba.
- Há também **Solicitar validação aprofundada** (Trinity), que reanalisa com a evidência registrada e devolve um parecer.
- Falso positivo e risco aceito "fecham sem mudar o código" (contam à parte de corrigido nos painéis). O status da IA (`Ainda presente`, `Resolvido`, `Aguardando varredura`) é separado do status manual; o painel tem filtro de divergência entre os dois.
- O campo de justificativa é uma linha só (`input`): escrever num parágrafo. Para preencher pelo Claude in Chrome, trocar o select com o setter nativo + evento `change` e digitar a justificativa com `type` no input focado.
- A árvore de acessibilidade do Claude in Chrome não enxerga o modal do achado: usar screenshot e, para ler opções, `javascript_tool` (só leitura).
- Comentários não têm edição nem exclusão (conferido em 2026-12-15): para corrigir um, publicar outro começando por "Correção do comentário anterior".
