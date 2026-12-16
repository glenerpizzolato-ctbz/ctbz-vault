---
name: inativos-telefone-internacional
description: "Como o bot main da Ultimate leva cliente com empresa inativa ao ponteiro 'Cliente Inativo': telefone BR (Id Empresa Count → Id Ativacao → usecase Clientes Inativos) x telefone internacional (Id Empresa Count v3 só conta → Id Empresa Auth com condição de inatividade, PRD-182915), e o caso de borda de 2+ inativas com número internacional"
metadata:
  type: reference
tags:
  - ultimate
  - clientes-inativos
  - telefone-internacional
  - whatsapp
conferido_em: 2026-12-15
prd: "[[PRD-182915]]"
---

# Cliente inativo no bot main: telefone BR x internacional

Bot `[prod] ctbz wpp main`. Relato do Glener em 2026-12-15, ao corrigir o [[PRD-182915]] (cliente inativo com telefone internacional recebia "Seu plano atual não possui atendimento via WhatsApp"). Mapa visual: [[inativo-tel-internacional-plano-sem-whatsapp]].

## Telefone BR sem empresa ativa

1. **Id Empresa Count**: a `buscar-por-telefone` (plataforma-crm-web) não acha empresa ativa.
2. Vai para **Id Ativacao**, que verifica **primeiro o processo de abertura** (`identificacao/processos/contagem`, ver [[endpoints-autenticacao-bot]]).
3. Sem processo, entra no usecase **Clientes Inativos**, que conta as empresas inativas do telefone e leva ao ponteiro **Cliente Inativo** (menu por motivo: inadimplência, cancelamento, baixa). Com 2+ inativas, o usecase pergunta o CNPJ.

Esse caminho não precisa de mudança: a inatividade é tratada dentro do usecase de clientes inativos.

## Telefone internacional

O cadastro da empresa guarda o número truncado como BR, então a `buscar-por-telefone` volta 0 e o bot usa a tabela de telefones internacionais ([[PRD-172999 - Cadastro de telefone internacional]]).

1. **Id Empresa Count**: o endpoint de listagem de empresas por telefone internacional (v3, `…/flags/tel-internacional/find`) devolve **só a contagem e os CNPJs**, sem status. A tabela `flags_telefone_internacional` não tem status nem plano, então ativa e inativa entram igual. Por isso a checagem de inatividade **não fica no Count**.
2. **Id Empresa Auth**: faz a consulta CNPJ (`GET …/dados-cliente/experts/cnpj/{cnpj}`), que traz os detalhes, inclusive `empresaInativa: true` e `motivoStatus` (ver [[endpoints-autenticacao-bot]], seção "Consulta CNPJ com empresa inativa").
3. **Condição nova (PRD-182915)**, no final do Id Empresa Auth: se a empresa é inativa, vai para o ponteiro **Cliente Inativo**. Ativa segue como antes (flags → Journey router).

Esse bloco só é alcançado por telefone internacional: o telefone BR sem empresa ativa nunca chega ao Auth, porque sai do Count para o Id Ativacao.

**Antes da correção**, a empresa inativa seguia do Auth para o roteador, que barrava por `possuiAcessoBasicoPadraoMultibeneficios: false` (o flag exige status ATIVO/RASCUNHO, em qualquer plano) com a mensagem de plano sem WhatsApp. Ver o caso em [[alerta-barrado-whatsapp]].

## O que mudou nos replies (lido em prd, 2026-12-15)

- **`Wpp Shared | Id Empresa Auth v04`** (`6b217e36dbabe3a55a8a0b8a`, cópia da v03 `6b19ac5cb18424847d126fd7`): o nó `COUNT_FLAGS_V2`, que ia para `Pointer | Journey router`, agora vai para a condição nova `empresaInativa is true` → `Pointer | Cliente Inativo`; senão, Journey router. Ordem do Auth: `jaAutenticouEmAtivoCsat` → consulta CNPJ → Básico sem COMERCIO e sem Jira finalizado → `Pointer | Id Ativacao` → Warmup → Flags → `COUNT_FLAGS_V2` → condição nova.
- **`Wpp Shared | Cliente Inativo v06`** (`6b2181346eeeaee23fa6995b`, cópia da v05 `6adf53db9ec3961c0056e499`): no início entraram `CNPJ doesNotExist` → caminho antigo (`count CNPJs inativos` pelo telefone: 0 → OTP, 1 → horário, 2+ → pergunta o CNPJ e `autentica CNPJ`) e, com `CNPJ` na sessão, `empresaInativa is true` → atalho para `business hours status` → menu por `motivoStatus`; `empresaInativa` falso → caminho antigo. O atalho evita perguntar o CNPJ duas vezes ao internacional com 2+ inativas; a segunda condição (18:21 UTC) evita que o Básico ativo sem Jira, que chega com `CNPJ`, passe pelo horário. O `motivoStatus` do atalho vem da `consulta CNPJ - Shared` (mapeado em 2026-12-15).
- **Ponteiros de teste**: `Pointer | Id Empresa Auth` (`6a9969f9187065f44b34c172`) e `Pointer | Cliente Inativo` (`6a15fb672bcd9a90f3dc7932`) com `telefone in [telefones de teste]` → versões novas; os demais → versões antigas. Tirar a condição na virada.

## Quem chega no Cliente Inativo com `CNPJ` na sessão

Levantado em todos os 577 replies do bot main (152 alcançáveis a partir do Welcome):

- Só **Id Ativacao** e **Id Empresa Auth** apontam para `Pointer | Cliente Inativo`.
- O Id Ativacao só chega ao Cliente Inativo quando não há processo de abertura; o `fetch 1st processo`, que grava `CNPJ`, fica no ramo com processo e não chega lá.
- Entram no Id Ativacao: o **Id Empresa Count** (0 empresas BR e 0 internacionais, ou 3 CNPJs errados; o Count não grava `CNPJ`, usa `cnpjTentado`/`cnpjPhoneInternational`) e o **Id Empresa Auth** (Básico sem COMERCIO e sem Jira finalizado; **com `CNPJ`** gravado pela consulta CNPJ).
- Gravam `CNPJ` nos replies alcançáveis: a consulta CNPJ (Auth e CSAT), o `flag tel internacional v2` (CSAT), o `fetch 1st processo` (Id Ativacao) e o `count CNPJs inativos`/`autentica CNPJ` (Cliente Inativo). A integração de desconexão também grava, mas não está em reply alcançável.
- `motivoStatus`: antes só o `count CNPJs inativos` e o `autentica CNPJ` gravavam; em 2026-12-15 entrou também na `consulta CNPJ - Shared` (`data.data.empresaLogada.motivoStatus`), para o atalho da v06 chegar ao menu do motivo.
- O Básico ativo sem Jira (Auth → Id Ativacao → Cliente Inativo, com `CNPJ`) passaria pelo horário antes do OTP; a condição `empresaInativa is true` do atalho o devolve ao caminho antigo.

## Caso de borda: 2+ empresas inativas com número internacional

O bot pergunta o CNPJ **duas vezes**: uma no caminho internacional (Count/Auth, para escolher entre os CNPJs da `listaCNPJs`) e outra dentro do usecase Clientes Inativos, que pede o CNPJ quando há mais de uma inativa. Corrigido no `Cliente Inativo v06` pela condição `CNPJ doesNotExist` (2026-12-15, em teste com os ponteiros restritos).

## Como testar

Plano completo: [[inativos-telefone-internacional-testes]].

## Bug: loop sem saída no CNPJ do telefone internacional (achado em 2026-12-15)

No `Wpp Shared | Id Empresa Count` (`6b19ae5e3f8fc1c681ad4aa1`, e também na `6a996986d7cec5465398a561`), quando o telefone internacional está em 2+ empresas e o cliente informa um CNPJ fora da lista, o bot responde "não encontramos" e pede de novo **sem limite**. A condição de saída lê `tryInputCnpjPhoneInternational > 2` (→ Id Ativacao `6707c47d2753436e7cdf474d`), mas a ação `increment tryInputCnpjPhoneInternat` (`6a99b0687bd90480775abbd2`) incrementa a key truncada `tryInputCnpjPhoneInternat`. Correção: trocar a key da ação. Já existia antes do PRD-182915 (teste A5 da PRD-182922). **Corrigido em 2026-12-16** pelo Glener: a ação passou a gravar `tryInputCnpjPhoneInternational` (a correção na ação compartilhada vale para todas as versões do Count) e o `Pointer | Id Empresa Count - Wpp Shared` (`6a9969d06a4b47e2aa6432e2`) aponta para a v3 `6b228ad2dd6146100019ebc0` para todos. Reteste A5 ✅: sai na 3ª tentativa. Armadilha: a tela mostra o nome da ação, e o que vale é `inputs[].key` (conferir pela `action/read-list`). Como achar: `POST /ai-agents/dashboard/api/action/read-list` lista as ações do bot com `inputs[].key`.
