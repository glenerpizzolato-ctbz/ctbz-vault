---
name: pipeline-tempo-atendimento-canais-admin
description: "atendimento-canais-admin: onde vai o tempo da pipeline (test-vitest 11–16 min no caminho crítico) e o que foi medido para acelerar (node em vmThreads: suíte −14 a −32%)"
metadata:
  type: reference
tags:
  - atendimento-canais-admin
  - ci
---

# Tempo da pipeline

Linha de base (15–16/12/2026): MR ~15–18 min, master ~21–26 min. Caminho crítico: `build` (1–3 min) → `test-vitest` (11–16 min, era ~7 em jul/2026) → `sonar-merge-request` (~1 min; `sonar` na master 5–7 min) → release. `semgrep-sast` (6–13 min) roda em paralelo e vira o próximo gargalo do MR.

- A config da pipeline do repo fica no `pipeline`, em `custom/ctbz/experts/atendimento-canais/atendimento-canais-admin.yml`; o `.gitlab-ci.yml` daqui só inclui o componente.
- Medido local (4 CPUs): suíte atual 304 s; com o projeto `node` em `vmThreads` e 3 arquivos num projeto `node-threads` (`useExportNotasPdf.test.ts`, `comunicacao-incidente.service.test.ts`, `whatsapp-custos.servico.test.ts`), 208 s no Node 22 e 590 × 685 s no Node 26, com coverage igual. Detalhes gerais em [[vitest-desempenho-no-ci]].
- Um teste chega a tentar ler o Firestore real (`access-control-store`) com as credenciais locais; no CI cai em ENOENT do `gcloud-api-key.json` e segue com o baseline.
- Plano e evidências: oportunidade "Aumentar velocidade pipe atendimento-canais-admin" no BahCode.
- Implementado em 2026-12-17 na branch `perf/PRD-183208` (PRD-183209), com a lista dos arquivos fora do `vm` na constante `TESTES_FORA_DO_VM` do `vitest.config.ts`; o `ctbz-check sonar-vitest` aceita a constante fora do `defineConfig`. Remedição local presa em 4 CPUs (`taskset -c 0-3`, só os projetos `node`): 67–90 s × 97–99 s na master.
- Medir numa máquina de 20 CPUs com carga alta (outras sessões) não serve: a suíte inteira deu ~100 s nas duas configs e oscilou ±20% entre rodadas. Use `taskset` e alterne branch/master.
- Armadilhas locais que não são da mudança: `importacao.arquivo.test.ts` ("preserva os caracteres exclusivos do Windows-1252") falha no Node 22 local também na master (o `TextDecoder("windows-1252")` dele devolve latin1; o CI usa Node 24), e `-ContatoDetail.test.tsx` ("acrescentar documento pelo cabeçalho") é intermitente com a máquina carregada e passa isolado.

## Evidência no CI (2026-12-17)

Merges: !288 (vitest `node` em `vmThreads`) às 12:44 e `pipeline`!3981 (test-vitest sem `needs: build`, cache por `pnpm-lock.yaml`, reporter `dot`) às 12:52.

| Cenário | test-vitest | Observação |
|---|---|---|
| Linha de base 09–16/12 (n=129) | mediana 756 s (p25 702, p75 812) | pipeline de MR: mediana 952 s (n=69) |
| Só o vitest (!288 ×2, master ×2, MR de teste) | 867, 581, 605, 610, 757 s | 867 s rodou com outras pipelines disputando o runner |
| Vitest + pipeline!3981, cache frio | 738 s | 31 s de `pnpm install` + 53 s salvando o cache |
| Vitest + pipeline!3981, cache quente | 685 s (vitest interno 609 s) | cache extraído em 13 s, sem install; o test começa junto com o build (~70 s a menos no caminho crítico); pipeline 793 s |

- Nada quebrou: !288 × master anterior com os mesmos 18.484 testes, 0 falhas e cobertura idêntica (38.560/38.619 linhas, 30.127/30.232 branches); `ctbz-check-test` verde; sonar-merge-request e release verdes.
- Log do test-vitest: 4,19 MB cortado → 0,89 MB com resumo, falhas e `All files`; o campo de cobertura do job, antes `null`, voltou (99,82%).
- **O pipeline!3981 só vale depois de o DevOps gerar uma tag do componente**: o `.gitlab-ci.yml` usa `ci-cd@$PIPE_COMPONENT_VERSION` (em 17/12, `1.19.21`, de 15/12) e o `custom/` é lido da versão do componente. Para testar antes da tag, um MR descartável com o componente no SHA do merge (o `ctbz-check-gitlab-ci-yml` falha e os scans de segurança ficam `skipped`, o resto roda).
- A falha de `increment-package-json-version` na master 3212965442 é corrida entre dois merges seguidos (a outra pipeline já tinha incrementado: "nothing to commit"), não é da mudança.
- Meta de <8 min no teste não atingida (~10–11 min): próximo passo é o sharding (passo 5). O cache é salvo a cada job (~30 s) mesmo sem mudar; `policy: pull` com um job que só aquece o cache evitaria.
