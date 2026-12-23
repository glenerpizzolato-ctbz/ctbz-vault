---
name: seguranca-indice
description: "Índice de notas de segurança: pentest, CVEs reportadas pelo Wiz, como mapear o serviço afetado para o repositório e o padrão de correção"
metadata:
  type: reference
tags:
  - seguranca-indice
---

# Segurança

- [[inventario-sistemas-engenharia-canais|Inventário de sistemas: exposição]] — o que está aberto na internet entre os sistemas do Engenharia Canais (sem autenticação, IAM, IAP, Kong) e o card que trata cada um
- [[cve-2026-111497-node2shell|CVE-2026-111497 (node2shell)]] — correção nos serviços Cloud Run (pin da imagem Node), planilha de acompanhamento e como achar o repositório real de cada serviço
- [[zendesk-apps-segredo-jwt|Segredo do JWT dos apps Zendesk]] — como o segredo chega na instalação (variável do GitLab -> zcli apps:update) e no Kong (Secret Manager); riscos: igual em dev e prd, impresso no log do deploy, variáveis sem mask
- [[vault-roleset-binding-por-recurso|Binding por recurso no vault-roleset]] — restringir a SA de runtime a tópicos/subscriptions do Pub/Sub é possível, mas exige ação manual do DevOps na SA do Vault a cada mudança
- [[keycloak-validar-jwt-realm-ctbz|Validar JWT do Keycloak (realm ctbz)]] — JWKS + RS256 + aud + iss; o `iss` muda com o host do login (kc x entrar) e dev e prd assinam com a mesma chave
- [[farol-mudar-status-achado|Farol: contestar ou fechar um achado]] — aba Linha do tempo: Mudar status (Falso positivo, Risco aceito…) com justificativa, Comentar, Registrar evidência e Solicitar validação aprofundada

## Pentest

- [[_pentest-indice|Pentest]] — ferramentas de pentest e revisão de segurança (Strix, skill security-audit): instalação, uso com o Claude e cuidados de escopo
