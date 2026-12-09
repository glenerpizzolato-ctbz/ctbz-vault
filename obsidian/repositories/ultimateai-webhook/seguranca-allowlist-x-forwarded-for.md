---
name: seguranca-allowlist-x-forwarded-for
description: "Achado P3 do Farol: a allowlist de IP do /webhook usa o último item do X-Forwarded-For; por que isso está certo na topologia atual (Cloud Run direto, sem LB) e quando deixaria de estar"
metadata:
  type: reference
tags:
  - ultimateai-webhook
  - seguranca
  - farol
---

# Allowlist de IP e o X-Forwarded-For

Achado do Farol `fd:23e62e45a04f…` (P3, severidade baixa, A05/CWE-918, "Confiança na borda"). Em 2026-12-09: `Novo`, `Sem varredura`, sem responsável.

- `src/server.ts`: `clientIp()` pega o **último** item do `X-Forwarded-For` (`.split(',').pop()`), e `isAllowedIp()` confere contra `ULTIMATEAI_ALLOWED_CIDRS` (404 se fora). Depois vem o token, comparado com `timingSafeEqual`, que é o controle principal.
- O código **não mudou** desde a allowlist (`3fc1bf3`, `5f14a54`); não houve correção como nos achados do `webhook-gitlab`.
- Na topologia atual o `.pop()` é o certo: o serviço é um Cloud Run com `ingress: all` chamado direto pelas URLs `*.run.app` (sem Load Balancer na frente), e o Google Front End acrescenta o IP real do cliente no fim do header; o que vem antes é o que o cliente mandou. Mesmo chamadas internas ao Cloud Run passam pelo GFE.
- Quando deixaria de estar certo: se o serviço for posto atrás de um HTTPS Load Balancer externo, o LB acrescenta `<ip-cliente>, <ip-do-lb>` e o último passa a ser o IP do LB. O efeito seria a allowlist barrar tudo (falha fechada), não aceitar IP forjado; precisaria passar a usar o penúltimo item.
- O que o Farol pede: confirmar ingress e número de proxies, derivar o IP pela posição certa e manter o token como controle principal. Saída razoável: registrar a topologia (comentário/teste do `clientIp`) e fechar como risco aceito, ou restringir o ingress e apagar a URL antiga (`-5qax7l65va-uc`, ver [[alerta-webhook-ultimate-scanner]]).
