---
name: create-international-phone
description: Cadastra em prd o telefone internacional (DDI diferente de +55) de uma empresa, pela API do atendimento-zendesk, sem a tela do front admin - consulta os números do CNPJ, cadastra se faltar e confere. Sem o telefone, só consulta. Use quando o usuário pedir para cadastrar/adicionar/consultar um número estrangeiro de um cliente, ou ao resolver um PRC do playbook PRD-172999.
argument-hint: "<cnpj> [telefone]"
---

# Cadastrar telefone internacional

```bash
~/ctbz-vault/skills/whatsapp/create-international-phone/scripts/telefone_internacional.py <cnpj> '+<DDI><número>'
```

- Sem o telefone, só lista os números do CNPJ (leitura).
- A saída é um JSON com `status`: `cadastrado`, `ja_cadastrado`, `consulta` ou `nao_confirmado` (sai com erro). `telefone` é o número como a API o gravou.
- **Grava em prd.** Numa conversa, mostrar o CNPJ e o número e esperar o "sim" do usuário antes de cadastrar. Na execução de um PRC pelo BahCode, a autorização é o playbook declarar o comando em `comandos`.
- O DDI e o número saem do chamado. Se estiver ambíguo (sem DDI, dois números, CNPJ diferente do título), não supor: parar e perguntar.
- A chave é a `ATENDIMENTO_ZENDESK_API_KEY` de prd do `.env` do `atendimento-canais-admin`; o script nunca a mostra.

## Erros

- **HTTP 400:** número brasileiro ou inválido (a mensagem diz qual).
- **HTTP 401/403:** chave do `.env` desatualizada.
- **Remover um número** não é com esta skill: `DELETE …/tel-internacional/empresa/<cnpj>` com body `{"telefone"}`. O `DELETE` sem o CNPJ remove o número de **todas** as empresas.

Testes: `python3 scripts/test_telefone_internacional.py`. Fechamento do PRC: playbook `PRCs/itens/PRD-172999 - Cadastro de telefone internacional.md` do vault.
