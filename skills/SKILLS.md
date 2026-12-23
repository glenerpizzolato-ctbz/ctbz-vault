# Skills de IA — CTBZ

Roteador das skills do ambiente corporativo CTBZ (Contabilizei), versionadas no `~/ctbz-vault` junto com o vault corporativo (`~/ctbz-vault/obsidian/`). As skills pessoais e as regras gerais (nomes, sub-pastas, formato, `argument-hint`, symlinks) ficam no dotfiles, em `~/dotfiles/docs/ai/skills/SKILLS.md`.

Mesmo sistema de índices do vault: uma pasta por domínio, cada uma com seu índice `_<dominio>-indice.md` listando as skills dela. Aqui fica só uma linha por domínio, nunca skills individuais.

O `~/dotfiles/installers/setup.sh --symlinks` também varre `~/ctbz-vault/skills/` (quando o repositório existe) e cria um symlink plano por skill em `~/.claude/skills/` e `~/.agents/skills/`. O nome da pasta da skill precisa ser único entre todos os domínios, inclusive os do dotfiles. Editar sempre aqui, nunca pelos symlinks.

Relatórios e planilhas gerados por uma skill vão sempre para `~/Downloads` (regra completa no `~/dotfiles/docs/ai/skills/SKILLS.md`).

Ao criar uma skill nova:

1. Colocar em `<dominio>/<skill>/SKILL.md`, ou `<dominio>/<contexto>/<skill>/SKILL.md` quando o domínio tem skills de mais de um contexto (ex: `impostos/tests/`, `zendesk/analyses/`), criando a pasta do domínio se nenhuma existente for um bom encaixe. O nome é todo em inglês e começa pelo verbo do contexto (`test-`, `analyze-`, `report-`, `find-`, `clean-`, `sync-`…), conforme "Nomes e sub-pastas" no `~/dotfiles/docs/ai/skills/SKILLS.md`.
2. Adicionar uma linha no índice do domínio. Se ele for novo, criar o índice e adicionar uma linha aqui.
3. Rodar `~/dotfiles/installers/setup.sh --symlinks` (ou criar o symlink à mão) para a skill aparecer nos harnesses.

## Domínios

- [Ativação](ativacao/_ativacao-indice.md) — teste do roteamento N1 Ativação do bot de WhatsApp por status do SOCI e validação do drop (grupo) de um ticket
- [Empresas](empresas/_empresas-indice.md) — massa de teste por plano, busca de empresas por telefone e autenticação no bot de WhatsApp
- [GCP](gcp/_gcp-indice.md) — catálogo de infraestrutura GCP no vault
- [GitLab](gitlab/_gitlab-indice.md) — abrir MR, tratar comentários de revisão e corrigir pipeline
- [Impostos](impostos/_impostos-indice.md) — regressão e relatório (dia 15) das notificações do agrupamento de guias e investigação por CNPJ de notificações não recebidas, e regressão do e-mail de holerite (experts-functions)
- [Jira](jira/_jira-indice.md) — sincronização das PRDs do vault com o Jira
- [Kong](kong/_kong-indice.md) — regressão das permissões por consumer de um serviço no API gateway (sondas por rota e tráfego real no log do Kong)
- [Notas fiscais](notas-fiscais/_notas-fiscais-indice.md) — listagem das NFS-e de uma empresa na plataforma e no experts-nfs, com o cruzamento das duas fontes
- [Repositórios](repositorios/_repositorios-indice.md) — dependências de cada repositório (o que consome e quem o consome) no vault
- [WhatsApp](whatsapp/_whatsapp-indice.md) — remoção segura de templates na WABA da Meta (dev e prd dividem a WABA), com backup e validação, e cadastro de telefone internacional
- [Zendesk](zendesk/_zendesk-indice.md) — analisar o CSAT Transbordo de tickets, buscar grupo por id/nome, fechar tickets de teste e mapear conversas afetadas por erros da Ultimate
