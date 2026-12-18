---
name: telefone-do-grupo-guia
description: De onde vem o telefone gravado em grupo_guia.contato (usado no WhatsApp do agrupamento) — telefone principal da Empresa no monolito, publicado pelo plataforma-faturamento-worker
metadata:
  type: reference
tags: [microsservico-agrupamento-guias, plataforma-faturamento-worker, agrupamento-guias]
---

# Telefone do `grupo_guia`

O telefone para onde vai o WhatsApp do agrupamento é decidido **no publicador do evento**, não no microsserviço: o microsserviço só copia o que chega.

1. **Publicação** (`plataforma-faturamento-worker`, `AgrupamentoGuiasFacade.enviaMsAgrupamentoGuia`/`buildDto`): para as empresas dos lotes do dia 15 (Experts Simples, Experts LP e BP LP desde 2026-10-22; antes só `EXPERT_ESSENCIAL`, ver [[envio-empresas-agrupamento-guias]]), monta o `EmpacotamentoGuiasDTO` com `responsavel`/`email` do `empresa.getResponsavel()` e `telefone(empresa.getNumeroTelefonePrincipal())`, e publica no tópico `agrupar-guias-empresa` (projeto `contabilizei-impostos`).
2. **Regra do telefone principal** (`contabilizei-back-core`, `Empresa.getTelefonePrincipal()`): primeiro telefone da `listaTelefone` da empresa com tipo `COMERCIAL`; se não houver, o primeiro `CELULAR`; se não houver, o primeiro da lista, qualquer tipo. `getNumeroTelefonePrincipal()` devolve só o `numero` (sem DDI), ou `""` se a empresa não tiver telefone. É o telefone **da empresa**, não o do responsável/sócio.
3. **Gravação** (`microsservico-agrupamento-guias`, `AgrupamentoGuiasConsumer` na sub `ms-agrupamento-guias.sub.agrupar-guias` → `GrupoGuiaServiceImpl.criaGrupoGuia`): grava `contato` (jsonb) = `{nome: dto.responsavel, email: dto.email, telefone: dto.telefone}`. A rota `POST /agrupamento-guias` aceita o mesmo DTO manualmente.
4. **Envio**: `ContatoDTO.fromJson` exige telefone não vazio (senão `DADOS_INCOMPLETO`) e o WhatsApp sai com `destino = "+55" + celular`.

## Nome do contato (`{{nome}}` do WhatsApp)

`responsavel` = `empresa.getResponsavel().getNome()` (`contabilizei-back-core`, `Empresa.responsavel` → entidade `Responsavel`): o **titular do cadastro/login** da empresa (CPF, e-mail e telefones próprios, acesso no SSO), definido na ativação (`CadastroAutomaticoEmpresaFacade`) ou na troca de responsável (`EmpresaFacade`, que também atualiza `nomeResponsavel`/`emailResponsavel` e o vínculo no SSO). Não é lido da lista de sócios (`Empresa.listaSocio`) no envio: na abertura/migração vem do login do processo (`criaObjetoResponsavel`), e no novo onboarding a troca de responsável (`NovoOnboardingFacade.trocarResponsavelDaEmpresa` → `EmpresaFacade.atualizarResponsavelDaEmpresaParaSocio`) copia nome e CPF de um **sócio ativo** escolhido, com e-mail e telefone digitados na tela. Costuma ser um sócio, mas o código não garante.

**Telefone do responsável é opcional no back-core:** a abertura (`CadastroAutomaticoEmpresaAbertura.criaObjetoResponsavel`) cria o `Responsavel` sem telefone nenhum; a migração usa a lista que vier no JSON (pode ser vazia); a troca no novo onboarding grava o que chegar, sem validar (string vazia passa). Nada disso afeta o agrupamento, que usa o telefone da empresa. Validação de front (telas de abertura/onboarding) não conferida. O e-mail do agrupamento é o mesmo `Responsavel`; o telefone não (é o da empresa). Conferido em 2026-12-18.

## Telefone notificado x telefone do responsável (2026-12-18)

Telefones do responsável no BigQuery (cópia do Datastore, atualizada no dia): `contabilizei-dataflow.dw_contabilizeiapp.Empresa.responsavel` = `Responsavel.id`, `Responsavel.listaTelefone[].value` = `Telefone.id` (`numero`, `tipoTelefone`). 58 mil dos 305 mil responsáveis não têm telefone. Nas 136.185 notificações de WhatsApp Experts de 202606–202611 (cadastro atual, normalizando para DDD+número): 88,2% o telefone notificado (da empresa) é um dos do responsável, 0,1% só difere no 9º dígito, 10,6% não é, 1,0% responsável sem telefone, 0,1% sem telefone no envio. Planilha da feature "Template do agrupamento Experts para Utility".

## Armadilhas

- O contato **congela na criação** do `grupo_guia`: o `reprocessar` (status de erro ou sem guia) reaproveita o registro e não atualiza `contato`; outra mensagem para a mesma empresa/período com grupo existente cai em `AgrupamentoJaExisteException`. Trocar o telefone na empresa depois do agrupamento não muda o destino daquela competência.
- Se a empresa tiver telefone fixo cadastrado como `COMERCIAL`, ele ganha do `CELULAR` e o WhatsApp vai para o fixo.
- O fluxo de diagnóstico de aumento de imposto (`DiagnosticoAumentoImpostoRecordServiceImpl`) resolve o telefone por outra regra parecida, `DadosEmpresaResponseDTO.resolverTelefone()` (primeiro `COMERCIAL`, depois `CELULAR`, sem fallback para outro tipo), a partir dos dados da empresa vindos da API.
