---
name: find-company-nfse
description: Lista as NFS-e de uma empresa (por CNPJ ou pelo ticket do Zendesk) em duas fontes e cruza as duas - a plataforma, com todas as notas, inclusive as emitidas direto nela pelo agente ou pelo cliente, e o banco do experts-nfs, com o que passou por ele (Copilot, AIDA, IA do WhatsApp, massivo, recorrente), com origem e ticket. Mostra número, situação, origem de cada nota e se ela passou pelo experts-nfs. Só leitura, prd ou dev. Use quando o usuário pedir as notas de um cliente, quiser confirmar se uma nota foi emitida (inclusive à mão na plataforma depois de um erro no Copilot ou no AIDA), conferir o impacto de um incidente por ticket ou saber por onde uma nota foi emitida.
argument-hint: "<cnpj> | --ticket <id> [--dia AAAA-MM-DD | --de AAAA-MM --ate AAAA-MM] [--env prd|dev]"
---

# Notas fiscais (NFS-e) de uma empresa

Só leitura. Junta as duas fontes onde uma NFS-e aparece:

| Fonte | O que tem | Como o script lê |
| --- | --- | --- |
| **Plataforma** | Todas as notas da empresa, emitidas por qualquer caminho: plataforma (agente ou cliente), Copilot, AIDA, IA do WhatsApp e importadas. O `logAlteracoes` diz a origem e o autor | `--via experts-nfs` (padrão): rota `GET /v3/notas-fiscais/plataforma/:cnpj` do Cloud Run do experts-nfs, com o identity token do `gcloud`. `--via direto`: `GET /notafiscal/listar-paginado/:cnpj` do importacao-notas-worker, com o token do SSO |
| **experts-nfs** | O que passou pelo experts-nfs: `origem` (`COPILOT_ACTIONS`, `AIDA`, `WHATSAPP_IA_V3`, `NOTA_RECORRENTE`…), `origem_id` (o ticket), `status` (inclusive `ERRO_PREF` e tentativas sem nota) e erro | tabela `nota_fiscal` pelo `psql` (serviço `prd_experts_experts_nfs`, só leitura). O script sobe o proxy se ele não estiver de pé e o derruba no fim |

A nota da plataforma ganha a coluna "No experts-nfs" quando bate com um registro do banco (pelo id gerado ou pelo número). Uma nota com "—" ali foi emitida fora do experts-nfs, em geral direto na plataforma.

## Passo a passo

1. Pegar o CNPJ, ou o ticket do Zendesk (o script acha o CNPJ pelo log de emissão do experts-nfs dos últimos 30 dias), o período (padrão: o mês atual; `--dia` para um dia só) e o ambiente (padrão **prd**).
2. Rodar:

    ```bash
    python3 -I ~/.claude/skills/find-company-nfse/scripts/nfse.py <cnpj> [--dia 2026-12-17] [--de 2026-10 --ate 2026-12] [--env prd|dev]
    python3 -I ~/.claude/skills/find-company-nfse/scripts/nfse.py --ticket 30760325 --dia 2026-12-17
    ```

    Opções: `--fonte plataforma|experts` (uma fonte só), `--via direto` (plataforma sem passar pelo experts-nfs), `--json` (saída bruta normalizada) e `--autor` (quem emitiu).
3. Responder com a tabela e a leitura dela, ex: "a nota nº 68 foi emitida pelo agente direto na plataforma às 14:50; a do Copilot do ticket X ficou em `ERRO_PREF`".

## Pré-requisitos

- `gcloud` logado, com acesso ao `contabilizei-experts-<env>` (invoker do Cloud Run e leitura de logs).
- Para o banco: `psql` com o `~/.pg_service.conf` gerado pelo `dbeaver-to-pgservice` e os aliases de proxy do dotfiles (`sql_exp_prd`/`sql_exp_dev`).
- Para `--via direto`: o token `sso_token_nfs_worker_<env>`, numa variável de ambiente ou no `.env` da coleção `~/repositories/experts-bruno/plataforma-importacao-notas-worker/`. Como gerar: vault, `apis/sso-token-dev-prd.md`. Sem ele, usar o padrão `--via experts-nfs`, que lê a mesma listagem (`listar-paginado`) pelo próprio experts-nfs.

## Cuidados

- **Dado pessoal**: o autor (e-mail do agente ou telefone do cliente) só aparece com `--autor`, e o CNPJ e o tomador são dado de cliente. Não levar nada disso para Jira, MR ou canal compartilhado. Lá, citar o ticket e o número da nota.
- **Horários**: tudo em BRT. A `dataEmissao` da plataforma já vem em BRT. O `createdAt` do banco é UTC, e o script converte.
- **Volume**: a listagem da plataforma é por mês e pode trazer centenas de notas numa empresa grande. Preferir `--dia` ou um período curto.
- Em dev, o `--via direto` aponta para o `contabilizeiapp-dev-02`.

## Referências

- Como rastrear emissão por ticket nos logs (guard de idempotência com `origemId`): vault, `repositories/experts-nfs/rastrear-emissao-por-ticket.md`.
- Caso de uso: impacto por ticket do incidente IP-4632 (2026-12-17), vault, `incidentes/experts-nfs-sem-banco-egress-2026-12-17.md`.
- Requisições no Bruno: `v3/nota-fiscal/plataforma/get-list-by-cnpj` (experts-nfs) e `notafiscal/listar-resumidas` (experts-bruno, `plataforma-importacao-notas-worker`).
