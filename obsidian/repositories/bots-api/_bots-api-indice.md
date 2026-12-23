---
name: bots-api-indice
description: "Índice de notas do repositório bots-api: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - bots-api
repositorio: bots-api
caminho: ~/repositories/bots-api
---

# bots-api

- [[corujao-fila-noturna-experts]] — quando o reroute (`re-route-ticket.usecase.ts`) manda o ticket direto para o Corujão ou volta para o grupo de origem
- [[alerta-barrado-whatsapp]] — origem e regras do alerta "Possível cliente com acesso barrado indevidamente no WhatsApp" (módulo barrado-whatsapp, Inatividade [Shared] closed + tag de CNPJ + resposta de plano sem WhatsApp)
- [[seguranca-keycloak-middleware-sem-assinatura]] — achado do Farol: o `KeycloakMiddleware` (rotas `/bff`) usa `jwt.decode` sem validar assinatura; o que afeta e como corrigir (e o achado irmão do `hasRole` fail-open)
- [[bots-api-kong-permissoes]] — artefato: mapa do Kong (rotas e consumers), uso real por consumidor e decK proposto para restringir por grupo. Regressão: [[testar-permissoes-por-consumer]]; o `.env` do `docs/bruno` tem a chave do `contabilizei-agents` (dev e prd) nas variáveis `DECK_BRUNO_EXPERTS_TO_BOTS_API_*`
- [[avisos-chatbot-bots-api]] — Avisos do Chatbot (`warning_messages`, `check-warning-message`): rotas, cache, tela no experts-admin e onde a Ultimate exibe (só Menu Inic Experts)
- [[docker-build-local]] — `docker build` local (o `.npmrc` do repo não tem token; o 401 aparece como `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION`) e onde roda em prod (GKE; o Cloud Run está parado)
- [[alertas-bots-api|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
Repositório em `~/repositories/bots-api`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[historico-mrs-bots-api|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[concierge-bots-api]] — rotas shared usadas pelo concierge (empresa/plano, horário EXPERTS, flags com `allow_concierge_experts_cd` pelo canais-adk; `list-cnaes-nbs` pelo BFF, sem uso no app), sem tela de gestão no bots-api, e como testar
- [[dependencias-bots-api|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[ecossistema-concierge|Ecossistema Concierge e Copilot]] — mapa geral (pasta concierge/): onde este repo entra, planos × funcionalidades e como testar ponta a ponta
- [[job-de-migration-com-pnpm-install|Job de migration quebrando no pnpm install]] — causa (variável do repo devops pipeline com pnpm install, sincronizada em 18/12/2026) e o valor certo do before_script
- [[testar-e2e-em-dev|Testar E2E em dev]] — port-forward no cluster privado (VPN) para chamar qualquer rota, já que o Kong só expõe parte delas e o token do Bruno de dev dá 403; banco pelo proxy dev
