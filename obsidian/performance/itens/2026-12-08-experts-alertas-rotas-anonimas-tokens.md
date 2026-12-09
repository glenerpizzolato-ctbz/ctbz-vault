---
name: 2026-12-08-experts-alertas-rotas-anonimas-tokens
description: "Correção de 2 achados P1 do Farol no experts-alertas: rotas públicas sem autenticação e erro 500 vazando tokens do Google Chat"
metadata:
  type: project
categoria: seguranca
data: 2026-12-08
impacto: medio
periodo: 2026QD3
jira: PRD-181363
---

# experts-alertas: rotas anônimas e vazamento de tokens (PRD-181363)

## Contexto

O Farol apontou 2 achados P1 no `experts-alertas`: as 3 rotas de alerta eram públicas na internet (qualquer um postava alertas forjados com phishing nos espaços internos do Google Chat) e o erro 500 devolvia o `AxiosError` com o token do webhook e a key.

## O que fiz

- Levantei pelos logs de prd quem chama de verdade (só o experts-service, 49 chamadas em 30 dias; as outras 2 rotas sem uso) e descobri que o deploy real sai do repo `pipeline`, não do bitbucket-pipelines citado pelo Farol.
- Corrigi o vazamento (500 genérico, log sem segredo), adicionei validação dos bodies (inclusive bloqueando link fora do console do GCP nos alertas), rate limit e a rota com grafia certa.
- Destravei o primeiro deploy pelo GitLab (projetos passaram a exigir gen2, pipeline!3819) e, na validação pós-deploy, achei em prd uma tag de tráfego `homolog` deixando pública uma revisão de 2024 com o código vulnerável e os tokens do Google Chat em texto puro, que contornaria todos os fixes e o fim do `allUsers`.
- Fechei o serviço com IAM do Cloud Run (sem `allUsers`) e fiz o chamador mandar ID token OIDC, com a ordem de deploy que não derruba o Feedback Hub.

## Resultado

5 MRs em 4 repositórios (experts-alertas !1 e !2, experts-service !154, pipeline !3815, experts-bruno !12); 1.0.53 no ar em dev e prd (gen2) desde 2026-12-08; achado da tag `homolog` + 50 revisões antigas com token em texto puro (PRD-181753). Falta remover a tag, apagar as revisões, grant de invoker, !3815 e rotação dos webhooks.

Na suíte E2E pós-merge (PRD-181753, 30+ cenários em dev e prd), reproduzi os dois exploits do Farol (agora 400), provei com falha real do Google Chat que o 500 não vaza segredo, confirmei que não houve vazamento histórico nos logs do experts-service e achei a dependência de ordem que derrubaria o Feedback Hub (redeploy sem `run.invoker`), além de 2 bugs menores (stack trace em JSON malformado e `Retry-After` vazio no Bun).

## Evidências

- [[seguranca-rotas-anonimas-prd-181363]]
- https://contabilizeicontabilidade.atlassian.net/browse/PRD-181363
- https://contabilizeicontabilidade.atlassian.net/browse/PRD-181753 (validação do deploy)
- [[cloud-run-tag-de-trafego-revisao-antiga]]
