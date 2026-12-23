---
name: file-transcriber-indice
description: "Índice de notas do repositório file-transcriber: como rodar localmente, como testar, fluxos e particularidades"
metadata:
  type: reference
tags:
  - repositories-indice
  - file-transcriber
repositorio: file-transcriber
caminho: ~/repositories/file-transcriber
---

# file-transcriber

Repositório em `~/repositories/file-transcriber`. Notas sobre ele (como rodar localmente, como testar, como funciona cada fluxo, particularidades), uma linha por nota.

- [[build-e-imagem|Build e imagem]] — file-transcriber: serviço Python (uv); o Node que o Wiz acusava vinha do basedpyright; lock deve ser gerado num container limpo do uv
- [[historico-mrs-file-transcriber|Histórico de MRs]] — MRs abertos e mergeados, registrados pelo BahCode
- [[dependencias-file-transcriber|Dependências]] — o que consome (repositórios, libs internas, infra GCP, bancos, terceiros) e quem o consome
- [[alertas-file-transcriber|Alertas]] — alertas do Terraform, criados à mão, regras do Grafana e monitor do Uptime Kuma, com links
