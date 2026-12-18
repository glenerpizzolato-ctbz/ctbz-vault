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

## Emissão massiva (domínio `emissao`, MRs !293–!295 em 2026-12-18)

Até 2026-12-17 a emissão massiva não gravava auditoria nenhuma, e o log do Cloud Run não tinha o e-mail do usuário: no incidente do PRD-183364 não deu para saber quem tentou criar o lote. Item 6 do plano de ação IP-4633. A corrente de MRs (em revisão em 2026-12-18) cobre:

- `lote.criado`, `nota.emitida` (`/emitir` e `/emitir-atendimento`), `whatsapp.enviado` (telefone mascarado) e `nota.excluida` (retrato da nota antes, lido pela rota com `?cnpj=&idLote=`), cada uma com `ok`, `bloqueado` (4xx) ou `erro`, pelo helper `comAuditoria` de `src/server/domains/emissao/emissao.audit.ts`.
- `planilha.importada`: **a planilha não é guardada** (tem CPF, nome e e-mail de tomadores). Ficam o SHA-256 do arquivo (prova qual arquivo foi usado), o lote e os números da leitura: linhas, notas, ignoradas por motivo, linhas de fora (amostra de até 200), valor total e tomadores distintos.
- Não auditados de propósito: o salvamento automático das linhas (`PUT /notas-fiscais-atendimento`) e o `/draft`, que gerariam um registro por digitação.

Armadilha nos testes: com a rota auditando, todo teste dela precisa mockar `#/server/audit`. Sem o mock, o `registrarAuditoria` real tenta gravar no Firestore do ADC local (`contabilizei-dev-01`), e quebra o teste que mocka `#/server/log` sem o `camposDeTrace`.
