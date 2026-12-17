---
name: testar-functions-dev
description: "Como disparar em dev o email-sender e o experts-clientes-emails do experts-functions para validar um deploy (ex: mudança de ingress), sem depender de chamada externa"
metadata:
  type: reference
tags:
  - experts-functions
  - testes
---

# Testar email-sender e experts-clientes-emails em dev

Usado na validação do PRD-183049 (2026-12-17), com ingress `internal`: as URLs `run.app` respondem 404 de fora, então o teste tem que entrar pelo gatilho real (Eventarc, Scheduler). O holerite tem skill própria (`test-payslip-email`, ver [[e2e-holerite-dev]]).

- **email-sender** (Eventarc no tópico `functions.p2p.email-sender`): `gcloud pubsub topics publish functions.p2p.email-sender --project contabilizei-experts-dev --message '{"template_name":"experts-disponibiliza-o-de-guias","to":[{"email":"<seu e-mail>"}],"variables":[]}'`. Conferir nos logs do `function-email-sender` `received message` e `emails enviados para o template`. Só o próprio e-mail como destinatário: a trigger do Eventarc não tem DLQ, um erro no Mandrill vira reentrega contínua.
- **experts-clientes-emails** (Cloud Scheduler `experts-clientes-emails-scheduler`, OIDC): em dev ele fica `PAUSED` (`paused = true` no Terraform) e o `gcloud scheduler jobs run` recusa com `Job.state must be ENABLED`. Fazer `resume`, `run` e `pause` em seguida (o estado final volta a `PAUSED`, igual ao Terraform). Nos logs: `incoming request` → `N clientes encontrados` → CSV em `gs://experts-ctbz-clientes-emails-dev/experts-clientes-emails/` → `sent google chat message`.
- Armadilha de shell: no zsh, `P="--location ... --project ..."; gcloud ... $P` não separa as palavras (`unrecognized arguments`); rodar em script bash.
