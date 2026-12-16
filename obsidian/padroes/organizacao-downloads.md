---
name: organizacao-downloads
description: "Arquivos gerados pelos agentes (artefatos, testes, retorno de skill, análises, relatórios) vão para uma pasta principal em inglês dentro de ~/Downloads, nunca soltos na raiz"
metadata:
  type: reference
tags:
  - padroes
  - downloads
---

# Organização do ~/Downloads

Tudo o que um agente gera para o usuário (PDF ou HTML de artefato, evidência de teste, retorno de skill, análise, relatório, export) vai para uma **pasta principal dentro de `~/Downloads`**, nunca solto na raiz. Os nomes de pasta são **em inglês**. Pedido do usuário em 30/11/2026, para o Downloads não ficar bagunçado.

| Pasta | O que vai nela | Exemplo |
| --- | --- | --- |
| `~/Downloads/artifacts/` | PDF ou HTML self-contained de um artefato do Claude, inclusive o arquivo do html-share | `artifacts/plano-api-avisos.pdf` |
| `~/Downloads/tests/` | Evidências e scripts de testes (E2E, regressão): GIF, print, vídeo, relatório do teste. Uma sub-pasta por card (`tests/e2e-<card>/`) ou, quando vem de uma skill `test-*`, por skill e execução (`tests/<skill>/<execução>/`) | `tests/e2e-PRD-180109/`, `tests/test-activation-n1-routing/2026-12-16/` |
| `~/Downloads/skills/` | Retorno de uma skill, uma sub-pasta por skill (e, com vários arquivos, por execução) | `skills/analyze-csat-overflow/2026-11-30/` |
| `~/Downloads/analyses/` | Análises e investigações pontuais fora de skill | `analyses/prc-155098/` |
| `~/Downloads/reports/` | Relatórios e planilhas avulsos (CSV, XLSX) fora de skill | `reports/tickets-ativacao-2026-11.csv` |

- **Evidência de teste vai sempre para `tests/`**, nunca solta na raiz nem em `skills/`, mesmo quando é gerada por uma skill de teste (`test-*`): é a exceção à regra de `skills/<skill>/`. Pedido do usuário em 16/12/2026.
- Se nenhuma pasta servir, criar outra **em inglês** na raiz do Downloads (ex.: `exports/`, `recordings/`) e acrescentá-la nesta tabela.
- Dentro da pasta principal, as sub-pastas e os arquivos usam slug do assunto: card (`e2e-PRD-180109`), skill ou data (`AAAA-MM-DD`).
- Arquivos intermediários (cache, rascunho) não vão para o Downloads: ficam no scratchpad da sessão.
- Ao citar o arquivo na resposta, dar o caminho completo (ex.: `~/Downloads/artifacts/plano-api-avisos.pdf`).

## Onde a regra já foi aplicada

- `~/dotfiles/docs/ai/skills/SKILLS.md`: os relatórios de skill vão para `~/Downloads/skills/<skill>/`, exceto evidências das skills de teste, que vão para `~/Downloads/tests/<skill>/`.
- Skills de teste migradas para `~/Downloads/tests/<skill>/` em 16/12/2026: `test-payslip-email`, `test-kong-consumer-permissions` e `test-activation-n1-routing`.
- `~/dotfiles/.config/CLAUDE.md` e [[compartilhar-com-o-time]]: o HTML do html-share vai para `~/Downloads/artifacts/<slug>.html`.
- **Pendente:** os scripts das skills corporativas que ainda gravam em pastas antigas na raiz (`relatorios/`, `investigacoes/`, `csat/`, `ultimate/`, `roteamento/`, `validar/`, `mapa…`). Migrar cada uma para `~/Downloads/skills/<skill>/` quando ela for mexida.

Relacionado: [[_padroes-indice|padrões]], [[_artefatos-indice|artefatos]].
