---
name: vault-roleset-binding-por-recurso
description: "Restringir a SA de runtime de um serviço a tópicos e subscriptions específicos do Pub/Sub (binding por recurso) no vault-roleset é possível, mas exige ação manual do DevOps: a SA do Vault não tem permissão para aplicar IAM no recurso sozinha"
metadata:
  type: reference
tags:
  - seguranca
  - iam
  - pubsub
  - vault-roleset
criado_em: 2026-11-30
---

# Binding por recurso (tópico/subscription) no vault-roleset

Dá para trocar os papéis `roles/pubsub.publisher`/`subscriber` no **projeto inteiro** por bindings em cada tópico e em cada subscription no `.hcl` do roleset (repositório vault-roleset):

```hcl
resource "//pubsub.googleapis.com/projects/<projeto>/topics/<topico>" {
 roles = ["roles/pubsub.publisher"]
}

resource "//pubsub.googleapis.com/projects/<projeto>/subscriptions/<subscription>" {
 roles = ["roles/pubsub.subscriber"]
}
```

Exemplo real: `gcp-roleset-kubernetes/contabilizei-dev-01/contabilizei-private-cluster-dev-01/atendimento-canais-dev/microsservico-agrupamento-guias.hcl` (e o equivalente de prd).

Primeiro caso feito: `microsservico-agrupamento-guias` (vault-roleset !764 dev e !765 prd, 30/11/2026), validado em [[validacao-iam-pubsub-por-recurso]].

> [!WARNING] Precisa de ação manual do DevOps
> Para criar um binding no recurso, a SA do Vault (a que o roleset usa para aplicar o IAM) precisa de permissão de `setIamPolicy` naquele tópico/subscription. Ela **não tem isso por padrão**: no agrupamento só funcionou porque o DevOps aplicou manualmente essa permissão na SA do Vault antes do merge. Numa próxima vez (outro serviço, outro projeto, ou tópico/subscription novo), o merge sozinho não consegue aplicar o binding; é preciso pedir ao DevOps para repetir essa ação manual. Nas palavras de quem fez: "consegui porque apliquei permissão na SA do vault para conseguir, mas numa próxima ele não consegue, aí essa ação que fiz tenho que fazer manualmente. Mas dá."

## Como pedir

1. Mapear no código o que o serviço publica (tópicos) e consome (subscriptions), por ambiente e projeto (inclusive cross-project, ex: tópico no CRM).
2. Abrir o MR no vault-roleset com os bindings por recurso e **avisar o DevOps antes do merge** para liberar a SA do Vault nos recursos (ou projetos) envolvidos.
3. Começar por dev, validar e só depois prd.

## Efeitos colaterais conhecidos

- O merge recria o roleset: a SA de runtime muda de nome (epoch) e o pod antigo fica alguns minutos com `UNAUTHENTICATED` até a troca. Evitar janelas críticas do serviço.
- Quem cria tópicos/subscriptions é a SA do pipeline (Terraform, `pubsub.editor`), que é outra; restringir a SA de runtime não afeta a criação. O `pubsub.editor` também não tem `setIamPolicy`, então aplicar binding por recurso via Terraform também exigiria um papel a mais.
- Renomear ou apagar o `.hcl` não apaga o roleset no Vault (a SA antiga continua viva com os papéis): limpar exige ação manual do DevOps.

## Relacionadas

- [[permissoes-projeto-sa]] — permissões de SA no vault-roleset
- [[rota-pubsub-sem-autenticacao]] — contexto (Farol P0) e mapeamento do agrupamento
- [[validacao-iam-pubsub-por-recurso]] — evidência da validação em dev e prd
