---
name: zendeskapp-whatsapp-ativo-indice
description: "Índice de notas do repositório zendeskapp-whatsapp-ativo: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - zendeskapp-whatsapp-ativo
repositorio: zendeskapp-whatsapp-ativo
caminho: ~/repositories/zendeskapp-whatsapp-ativo
---

# zendeskapp-whatsapp-ativo

Repositório em `~/repositories/zendeskapp-whatsapp-ativo`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[projeto-x-atendimento]] — mapa de ponta a ponta: o que o Projeto do template, o Atendimento do envio e a categoria Meta definem (WABA, número, filas, categoria, resposta, opt-out), com link para a página visual
- [[permissoes-por-grupo]] — como as opções (ex: ATIVACAO_MIGRACAO) são liberadas por grupo do Zendesk via settings `permissionGp*`
- [[dependencias-zendeskapp-whatsapp-ativo|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[inativar-x-deletar-template]] — Inativar (`dont_remove_in_meta=true`) x Deletar (remove da Meta) e o Ativar desabilitado para `isDeletedInMeta`
