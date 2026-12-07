---
name: timeout-de-client-no-codigo
description: "Timeout de client HTTP fica como constante no próprio client, não como variável de ambiente no configmap; o configmap leva só o que muda por ambiente (URL, credencial)"
metadata:
  type: feedback
tags:
  - padroes
  - configmap
  - http
atualizado_em: 2026-12-07
---

# Timeout de client HTTP fica no código

Ao criar um client HTTP (ex: `src/infra/clients/<servico>/`), o timeout é uma constante exportada do próprio client (ex: `export const TIMEOUT_RELACIONAMENTO_MS = 2_500;`, com um comentário do porquê do valor), usada direto na chamada. Não criar `APP_SERVICES_<SERVICO>_TIMEOUT_MS` no schema de env nem no k8s-configmap. O configmap leva só o que de fato muda por ambiente: URL e credencial.

**Why:** na PRD-181297 (atendimento-zendesk, client do relacionamento-service, 07/12/2026) a primeira versão expôs o timeout como env var no configmap de dev e prd, e o Glener pediu: "Não gostei do tempo de timeout estar em uma variável no configmap, ela poderia ficar dentro do client". A variável foi removida dos MRs !304/!305 (atendimento-zendesk) e !477 (k8s-configmap).

**How to apply:** client novo ou revisão de client: timeout como constante no arquivo do client e testado no spec pelo valor da constante; se algum dia precisar variar por ambiente, discutir antes de criar a variável.
