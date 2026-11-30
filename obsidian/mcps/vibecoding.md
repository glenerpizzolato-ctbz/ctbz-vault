---
name: vibecoding
description: "MCP Vibecoding: cria, conecta nos dados da empresa (Jira, GitLab, Sentry, BigQuery, planilhas, IA) e publica apps internos pelo Claude, sem programar; como conectar, pedir, publicar, travas comuns e liberações pelo suporte. Também publica no HTML Share"
metadata:
  type: reference
tags:
  - mcps
  - vibecoding
  - ia
---

# Vibecoding (MCP)

Conector para pessoas de qualquer área criarem apps internos conversando com o Claude: ele cria o app, conecta nos dados da empresa e publica (só quem tem login da empresa abre). Guia oficial: https://outline.ctbz.com.br/doc/vibecoding-quick-start-m1y16Ym3E3 (lido em 30/11/2026). Projeto GCP `ctbz-vibe-coding`, código no grupo `ctbz/vibe-coding` do GitLab.

## Conectar

- URL do MCP: `https://vibecoding-mcp-549865414793.us-central1.run.app/mcp`.
- Já é conector da organização (`claude.ai Vibecoding`): no Claude Code, `/mcp` → `claude.ai Vibecoding` → Authenticate com a conta Google **da empresa**. Alternativa: `claude mcp add --transport http vibecoding <url>` e `/mcp`.
- No claude.ai: Personalizar → Conectores → Vibecoding → Conectar. Adicionar não é ativar: ligar na conversa pelo `+`.
- Conferir: "Quais fontes de dados do Vibecoding eu posso usar?" (deve listar Jira, GitLab, planilhas…).

## Usar

1. Pedir com nome, o que mostra e quem usa ("Crie um app chamado X que mostra Y, para Z usarem").
2. Na 1ª vez com cada sistema (Jira, GitLab, Sentry, planilha), ele devolve um link de autorização: entrar, aprovar e repetir o pedido.
3. Ajustar um pedido por vez; pedir para alguém testar sem ajuda.
4. "Pode publicar" → link do app.

Fontes hoje: BigQuery da empresa, planilhas Google, Jira Contabilizei, Jira CTBz Saúde do Cliente, GitLab, Sentry e IA generativa. Começar por um painel de leitura com uma fonte só. Recursos novos (exportar Excel, manipular PDF) pedem Claude Code ou Desktop.

## Garantias e travas

- Cada pessoa vê só o que já podia ver; os apps só leem (não alteram bases); consultas caras são bloqueadas; só componentes aprovados.
- "Acesso negado" ao usar IA e "perguntas aos dados" = liberação por pessoa no canal de suporte da plataforma; "Componente não liberado" = pedir inclusão (o Claude escreve a mensagem).
- "Consulta muito pesada" = filtrar período; "Perdi acesso ao código do app" depois de 7 dias parado = "renova o acesso ao app [nome]".
- Usar dados de exemplo enquanto desenvolve e alinhar com a liderança antes de divulgar app com dado sensível.

## HTML Share

O mesmo conector publica, atualiza e lê HTMLs do HTML Share (comentários, assinaturas, marcações): ver [[compartilhar-com-o-time]].
