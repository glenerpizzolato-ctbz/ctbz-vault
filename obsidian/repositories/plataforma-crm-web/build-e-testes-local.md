---
name: plataforma-crm-web-build-e-testes-local
description: "plataforma-crm-web: o código está no GitLab (ctbz/atendimento/geral/plataforma-crm-web), não no Bitbucket do origin do clone; libs br.com.contabilizei (parent, back-core, sso-client...) só no registry Maven do GitLab, o Artifactory dá 403; como rodar os testes e o ktlint"
metadata:
  type: reference
tags:
  - plataforma-crm-web
  - maven
  - testes
repositorio: plataforma-crm-web
atualizado_em: 2026-12-04
---

# Build e testes locais do plataforma-crm-web

- **Remote**: o `origin` do clone (`~/repositories/plataforma-crm-web`) ainda aponta para o Bitbucket (`contabilizei-ninjas/plataforma-crm-web`), parado em jul/2026. O código vivo está no GitLab, `ctbz/atendimento/geral/plataforma-crm-web` (id `85855645`, branch padrão `master`, MRs ali). Existe outro projeto com o mesmo nome em `ctbz/cross-sell/geral/` (id `85854737`, parado desde ago/2026): não é o certo. Em 04/12/2026 o clone ganhou o remote `gitlab`; worktrees devem sair de `gitlab/master` e dar push em `gitlab`.
- **Dependências Maven**: o Artifactory (`ctbz-central`) devolve 403. O `contabilizei-back-parent`, o `contabilizei-back-core`, o `contabilizei-sso-client` e companhia estão no registry do GitLab (projeto `ctbz/devops/recursos/packages`, id `66189044`). Baixar cada `pom`/`jar` que faltar para o `~/.m2` pelo `glab api "projects/66189044/packages/maven/br/com/contabilizei/<artifactId>/<versão>/<arquivo>"` e apagar os `*.lastUpdated` (receita completa em [[rodar-testes-localmente-microsservico-agrupamento-guias]]). Rodar `./mvnw -q dependency:resolve` em loop até não faltar nada: em 04/12/2026 faltaram back-parent 2.0.4, back-core 1.1.286, sso-client 3.0.11, notificacao-lib-core/parent 0.0.17 e contabil-eventos 1.0.123.
- **Testes**: `env -u MAVEN_CONFIG ./mvnw -B test -Dtest='<Classe>*Test' -Dsurefire.failIfNoSpecifiedTests=false`. Os testes são Kotlin com MockK; para mockar um `object` Kotlin da lib (ex: `ProcessoMigracaoDAO`) usar `mockkObject(ProcessoMigracaoDAO)`, sem `.INSTANCE`. Lint: `./mvnw -q antrun:run@ktlint`.
- **ProcessoMigracao**: entidade e DAO ficam no `contabilizei-back-core` (`br.com.contabilizei.migracao`), então o crm-web lê o processo de migração direto (`ProcessoMigracaoDAO.get(empresa.idProcesso)`). Usado no `statusProcessoMigracao` do `dados-cliente` (MR !33).
