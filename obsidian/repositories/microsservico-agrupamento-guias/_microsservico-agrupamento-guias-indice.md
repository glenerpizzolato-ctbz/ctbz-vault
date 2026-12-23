---
name: microsservico-agrupamento-guias-indice
description: "Índice de notas do repositório microsservico-agrupamento-guias: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - microsservico-agrupamento-guias
repositorio: microsservico-agrupamento-guias
caminho: ~/repositories/microsservico-agrupamento-guias
---

# microsservico-agrupamento-guias

Repositório em `~/repositories/microsservico-agrupamento-guias`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- **Visão geral**: artefato [[fluxo-microsservico-agrupamento-guias|Fluxo do agrupamento de guias]] (https://claude.ai/artifact/6TkJ23hHb6AfkvDTbyPPHL) — o fluxo inteiro numa página, do cron do dia 15 ao callback; o `docs/architecture.drawio` do repo está desatualizado em partes
- [[gatilho-agrupamento-e-sem-guia|Gatilho do agrupamento e grupos sem guia]] — 3 crons do App Engine no dia 15 00:00 (sem BP Simples) e por que `AGRUPAMENTO_SEM_GUIA` não volta com evento de guia
- [[alertas-microsservico-agrupamento-guias|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links

- [[notificacao-agrupamento-experts-bp-lp|Notificação do agrupamento: Experts x BP LP]] — crons, tópicos compartilhados, roteamento por `pertenceBpLp()` e services comuns/específicos de e-mail e WhatsApp
- [[PRD-174011 - Cliente não recebe notificação do agrupamento de guias|PRC: cliente não recebe notificação do agrupamento]] — como investigar por competência (grupo_guia, controle_notificacao, controle_guias) e por que `GUIAS_AGUARDANDO_GERACAO` nunca é retentado
- [[notificacao-individual-guias-x-agrupamento|Convivência com a notificação individual do experts-service]] — `ERRO_NOVA_GUIA` sem renotificar, listas de impostos divergentes e dependência da rota `enviou-notificacao-agrupamento`
- [[telefone-do-grupo-guia|Telefone do grupo_guia]] — telefone principal da Empresa (COMERCIAL > CELULAR > primeiro) definido no plataforma-faturamento-worker e congelado em `grupo_guia.contato`
- [[metadados-whatsapp-hubspot|Metadados do WhatsApp para o HubSpot]] — chaves de grupo, guias e parcelas do `MetadadosGuiaFactory` (evento `whatsapp_ativo`), formatos e quando ficam ausentes
- [[rodar-testes-localmente|Rodar os testes localmente]] — `contabilizei-sso-client` 3.0.9 só no registry do GitLab (403 no Artifactory): baixar o .pom/.jar pelo `glab api` para o `~/.m2`; `application-local` de dev no stash do repo principal ; `-Dtest` com `@Nested` exige curinga; validar troca de template de e-mail local com envio em prod (sem deploy em dev)
- [[notifications-regression-tests|Testes de regressão das notificações]] — fluxo, crons, regras de elegibilidade, templates e catálogo de cenários (Experts SN, Experts LP, BP LP, diagnósticos) com a skill `test-grouping-notifications`; só o contato de teste
- [[agrupamento-guias-bigquery|Dados no BigQuery]] — fonte atual é o CDC (`contabilizei-data...ms_agrupamento_guias_{raw,trusted}`, trusted D-1 às 03:00 UTC); o legado `dw_ms_agrupamento_guias` está congelado desde 19/10
- [[relatorio-notificacoes-dia-15|Relatório das notificações do dia 15]] — status em prod por segmento × canal (skill `report-grouping-notifications`): fontes, cruzamento `external_id` ↔ `mensagem_ativa.id_message_broker`, como ler, quando rodar, migração para o service e histórico
- [[nome-whatsapp-agrupamento-experts|Qualidade do nome no WhatsApp Experts (artefato)]] — de onde sai o `{{nome}}` (`nome_responsavel` = `grupo_guia.contato.nome`, vazio já vira `DADOS_INCOMPLETO`) e quantos envios teriam o nome certo em 12 meses

- [[replicar-features-no-agrupamento-guias-service|Replicar features no agrupamento-guias-service]] — **regra**: feature de notificação mergeada aqui que não exista no service vira work-item no GitLab dele; como conferir e controle do que já foi aberto

A parte de notificação foi portada para o [[_agrupamento-guias-service-indice|agrupamento-guias-service]] em 2026-10-15 (ver [[arquitetura-e-migracao|arquitetura e migração]]); até a virada, as duas implementações coexistem.

- [[rota-pubsub-sem-autenticacao|Rota /pubsub sem autenticação (Farol P0)]] — o que está exposto de fato (Kong key-auth+ACL com 5 consumers, rede do cluster sem nada) e a correção
- [[validacao-iam-pubsub-por-recurso|Validação do IAM do Pub/Sub por recurso]] — evidência de 30/11/2026 depois do vault-roleset !764/!765: bindings por tópico e subscription, troca da SA nos pods (janela de ~2 min de `UNAUTHENTICATED` em prd), regressão em dev 45/46 OK, tráfego em prd e como revalidar no dia 15
- [[vault-roleset-binding-por-recurso|Binding por recurso no vault-roleset (genérica)]] — funciona, mas exige ação manual do DevOps na SA do Vault a cada mudança de tópico/subscription
- [[historico-mrs-microsservico-agrupamento-guias|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[dependencias-microsservico-agrupamento-guias|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[seguranca-farol-bfla-bola]] — achados do Farol (P2): rotas de job/lote/exclusão sem autorização (BFLA) e consultas de diagnóstico/guia sem verificar o dono (BOLA); rotas, chamadores e correção
