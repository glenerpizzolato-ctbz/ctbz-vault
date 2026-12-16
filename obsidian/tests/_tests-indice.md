---
name: tests-indice
description: "Hub dos roteiros de teste (preparação de massa, como disparar fluxos e conferir resultado) por domínio e por repositório"
metadata:
  type: reference
tags:
  - tests-indice
---

# Testes

Roteiros para preparar massa de teste, disparar fluxos e conferir o resultado nos sistemas da Contabilizei, principalmente em dev. Uma nota por roteiro em `itens/`.

## Visões

- [[tests/_por-dominio|Por domínio]]
- [[tests/_por-repositorio|Por repositório]]

## Regras gerais

- **Testes de WhatsApp: não acessar o WhatsApp Web do Glener.** O Claude não abre o WhatsApp Web (claude-in-chrome), não lê conversas e não envia mensagens. Pedir ao Glener para enviar ou responder (texto exato e, se importar, o momento) e aguardar a confirmação dele antes de seguir; conferir o resultado pelo Zendesk e pela Ultimate. Receita em [[testar-bot-whatsapp]]. Motivo (conferido nos termos em 2026-12-15): os Termos de Serviço do WhatsApp proíbem "auto-messaging" e uso "through automated means" e "non-personal use" sem autorização; a central de ajuda (faq.whatsapp.com/5957850900902049) diz que classificadores automáticos banem contas por isso. WhatsApp Web não é citado nominalmente, mas o número pessoal do Glener corre risco de banimento; o caminho automatizado autorizado é a WhatsApp Business Platform (Cloud API).
- **E2E com Cypress/Chrome no Linux: o idioma do navegador vem do ambiente.** O Chrome usa `LANG`/`LANGUAGE` (a flag `--lang` e `intl.accept_languages` não mudam o idioma de widgets como o Zendesk Messaging). As imagens de CI costumam fixar `LANG=pt_BR`, então seletores por texto/`aria-label`/`title` que passam numa máquina em inglês quebram na pipeline. Rodar local com `LANGUAGE=pt_BR:pt LANG=pt_BR.UTF-8` para ficar igual ao CI. Caso real em [[rodar-testes-e2e-plataforma-crm]].

## Estrutura

- `itens/<slug>.md`: um roteiro por nota, com o front-matter `dominio` (lista), `repositorios` (lista), `ambiente` e `atualizado_em`.
- Novo roteiro: criar a nota em `itens/` e adicioná-la nas duas visões.

## Vocabulário

- **dominio:** mesmo vocabulário de [[PRDs/_prds-indice|PRDs]]: `atendimento`, `copilot`, `csat`, `impostos`, `monitoria-ia`, `notas-fiscais`, `notificacoes`, `plataforma`, `ultimate`
- **repositorios:** nome do repositório em `~/repositories` (ou `dotfiles`/`ctbz-vault` para scripts e skills próprios)
- **ambiente:** `local`, `dev`, `prd`
