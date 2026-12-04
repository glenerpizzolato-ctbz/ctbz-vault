---
name: 2026-11-03-incidente-ip-4361-ultimate
description: "Incidente IP-4361 nos bots de WhatsApp: diagnóstico e post-mortem"
metadata:
  type: project
tags:
  - performance
titulo: "Incidente IP-4361 nos bots de WhatsApp: diagnóstico e post-mortem"
data: 2026-11-03
periodo: 2026QD3
categorias:
  - incidente
  - outros-times
impacto: alto
fontes:
  - "[[processo-incidentes-ip]]"
  - "[[eventos-de-erro-ultimate]]"
  - "[[monitor-mensagens-sistema-indisponivel]]"
  - "[[abertura-automatica-ip-grafana]]"
  - "[[proposta-ajuste-alerta-ultimate-ip]]"
  - "[[causa-raiz-zendesk-ai-agents-2026-11-03]]"
---

# Incidente IP-4361 nos bots de WhatsApp: diagnóstico e post-mortem

- **Período:** 2026QD3 · **Categorias:** incidente, outros-times · **Impacto:** alto

## Contexto

Em 2026-11-03 os bots da Ultimate entraram em erro em massa: coincidiram um incidente da Zendesk nos AI Agents e o enum novo `PRECOS_2027` em 8 planos, que quebrava serviços do nosso lado.

## O que fiz

Separei as duas causas pelos eventos do `ultimateai-webhook` (`Technical Error` ~2.100 em 30 min da Zendesk; `Action Failed` de ~1/h para ~110/h nosso), mapeei as versões do texto de erro, registrei o relato, escrevi o post-mortem no Outline e resolvi o IP. Mostrei que o monitor de mensagens de erro pegava só 1 de 5 variantes e que o alerta do Grafana (08:18) não abriu o IP automaticamente por falha na integração do JSM Ops (aberto à mão às 08:59).

## Resultado

Incidente documentado e fechado, textos de contingência revertidos (PRD-175013) e dois gaps de monitoramento identificados com causa. Desde 16/11/2026 os dois gaps estão fechados: a integração de Canais no JSM Ops e o webhook do chat web funcionam, e um incidente geral da Ultimate abre IP sozinho (regras em P1, sem falso positivo na validação de uma semana). Na simulação com os dados do IP-4361, o IP abriria às ~08:22, contra 08:59 da abertura manual.

Apresentado na call de incidentes como exemplo de diagnóstico de incidente de fornecedor com causa separada do nosso lado e os gaps de monitoramento corrigidos.

## Evidências

- Post-mortem: [IP-4361 no Outline](https://outline.ctbz.com.br/doc/ip-4361-r3NlcCxCiH) (seções "Alertas de abertura automática", linha do tempo de 09/11 e 16/11, itens de ação)
- Jira: [IP-4361](https://contabilizeicontabilidade.atlassian.net/browse/IP-4361), [PRD-175013](https://contabilizeicontabilidade.atlassian.net/browse/PRD-175013), plano de ação [IP-4381](https://contabilizeicontabilidade.atlassian.net/browse/IP-4381) e sub-task [IP-4383](https://contabilizeicontabilidade.atlassian.net/browse/IP-4383), chamado [EC-1704](https://contabilizeicontabilidade.atlassian.net/browse/EC-1704) (contact point, DevOps)
- [[processo-incidentes-ip]]
- [[eventos-de-erro-ultimate]]
- [[monitor-mensagens-sistema-indisponivel]]
- [[abertura-automatica-ip-grafana]]
- [[proposta-ajuste-alerta-ultimate-ip]] (simulação dos limiares com 40 dias de dados)
- [[causa-raiz-zendesk-ai-agents-2026-11-03]] (causa informada pela Zendesk)

## Desdobramento: abertura automática de IP (04/11/2026)

- Investiguei por que o alerta do Grafana, que disparou às 08:18, não abriu o IP sozinho. Mapeei o caminho Grafana → JSM Ops → IP, comparei a configuração com a do time de notas (que abre IP) e descobri que a integração de Canais no JSM Ops não existia e que as regras chegariam como P3, por não terem `severity`. Com o Gabriel Egydio, a integração foi criada, e abri o chamado EC-1704 (Engenharia Cross) para criarem o contact point. Nota: [[abertura-automatica-ip-grafana]].

## Atualização 04/11/2026: chat web nos alertas

Descobri que o bot do chat web (`[prod] ctbz chat main`) nunca mandava eventos ao `ultimateai-webhook`: nos 30 dias anteriores, nenhuma chamada dele chegou ao serviço, nem recusada. O webhook dele estava desativado na Ultimate. Depois de ativado, validei o evento de teste no log e conferi que as 7 regras do Grafana cobrem qualquer bot. Assim, o chat web (866 conversas afetadas no incidente) passou a ter alerta em tempo real sem mudar código. A ação foi registrada no post-mortem e no plano de ação [IP-4381](https://contabilizeicontabilidade.atlassian.net/browse/IP-4381).

## Atualização 06/11/2026: causa raiz da Zendesk

- A Zendesk enviou a análise do evento: rotação de segredo entre os serviços dos AI Agents que não propagou (HTTP 401). Resumi com uma explicação simples no post-mortem, na linha do tempo e no IP-4361. Nota: [[causa-raiz-zendesk-ai-agents-2026-11-03]].

## Atualização 09/11/2026: contact point criado e proposta de limiar com dados

- O contact point `ATENDIMENTO CANAIS - V2` foi criado pelo DevOps (EC-1704), ligado à integração nova de Canais no JSM Ops.
- Para não abrir IPs por engano, simulei os limiares do alerta com 40 dias de dados da métrica `ultimateai_events` e o histórico de disparos do Grafana. Mostrei que o Technical error quase não tem ruído (só 2 episódios acima de 10 em 40 dias) e que o ruído do chat vem de outras regras (Falha de integração: 12 disparos; Webhook respondendo erro: 15, num padrão diário às 20h40). A proposta (regra agregada ≥20 em 5 min por 5 min, implantação em duas fases) pegaria só o IP-4361, 37 min antes da abertura manual. Ver [[proposta-ajuste-alerta-ultimate-ip]].

## Atualização 16/11/2026: abertura automática de IP ativa e plano de ação concluído

- Depois de uma semana de validação sem nenhum disparo nem falso positivo, as duas regras de abertura automática passaram para P1 (`og_priority: P1`). Um novo incidente geral da Ultimate passa a abrir o IP sozinho: na simulação com os dados do IP-4361, a regra de volume abriria o IP às ~08:22, contra a abertura manual às 08:59.
- Plano de ação IP-4381 e IP-4383 concluídos, post-mortem atualizado.
