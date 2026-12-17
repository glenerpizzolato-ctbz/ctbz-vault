---
name: atendimento-canais-admin-auditoria
description: Onde fica a trilha de auditoria do atendimento-canais-admin (coleção auditoria do Firestore canais-admin, mais linha no stdout) e como a tela /admin/auditoria a mostra
metadata:
  type: reference
tags: [atendimento-canais-admin, auditoria]
---

# Auditoria do atendimento-canais-admin

- **Onde fica**: não é tabela SQL. É a coleção `auditoria` do Firestore, banco `canais-admin`, nos projetos `atendimento-canais-dev` e `atendimento-canais-prd`. Um documento por evento, id automático, só inclusão (append-only). Uma coleção para todos os domínios, separados pelo campo `dominio`, com os dados do domínio em `detalhes`.
- **Cópia no log**: `registrarAuditoria` (`src/server/audit.ts`) emite antes a linha no stdout (Cloud Logging, com os campos do domínio na raiz do `jsonPayload`), que fica só 30 dias no bucket `_Default`. A gravação no Firestore nunca derruba a operação: se falhar, sobra a linha do log.
- **Filtrar por domínio** exige o índice composto `dominio asc + ts desc` na coleção `auditoria` (comando no topo de `audit.ts`).
- **Tela**: `/admin/auditoria` lê pela rota `src/routes/api/admin/auditoria.tsx` uma janela de eventos (50 por padrão) e mostra num componente de tabela (`-TabelaAuditoria.tsx`, TanStack Table, com linhas expansíveis para `alteracoes`/`envolvidos`/`metadados`, 25 por página). `detalhes.metadados` (desde 2026-12-16) é a terceira chave reservada: lista de `{rotulo, valor, link?}` já rotulada para leitura (link só http/https), exibida no bloco "Informações do registro" e incluída na busca, para o domínio mostrar fatos legíveis sem ramo por domínio na tela. Busca e filtros rodam no cliente, sobre a janela já carregada (`-janela.ts`).

Relacionadas: [[status-template-email]], [[sustentacao-zendesk-merge-usuarios]].

## O que não entra na auditoria (conferido em 2026-12-17)

- A emissão massiva (`/api/emissao/lotes-massivos`) não chama `registrarAuditoria`. Nem a criação de lote nem as falhas aparecem na coleção `auditoria`.
- O log do Cloud Run `atendimento-canais-admin-prd` (projeto `atendimento-canais-prd`) registra a chamada (`Consulta na Emissão: …` e `Falha upstream em … status 500`, campos `rota`, `status`, `erro`), mas **sem o e-mail do usuário**. Não dá para saber quem tentou. Visto no incidente do PRD-183364.
