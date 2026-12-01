# Ativação

Skills sobre a ativação de clientes (processos de abertura e o atendimento do bot de WhatsApp para quem está abrindo empresa). Uma seção por contexto (a sub-pasta, que também é o prefixo do nome da skill) e uma linha por skill, com os assuntos que ela cobre.

## Testes (`tests/`)

- [test-activation-n1-routing](tests/test-activation-n1-routing/SKILL.md) — teste em prd do roteamento N1 Ativação do bot (status do SOCI → grupo do ticket): preparação do processo de teste (telefone e plano Experts), ciclo por cenário (transição do SOCI, statusJira, envio no segundo :30, grupo no Zendesk, fechamento sem CSAT, evidência no Jira) e relatório OK/falhou

## Análises (`analyses/`)

- [analyze-activation-drop](analyses/analyze-activation-drop/SKILL.md) — explica por que um ticket de WhatsApp caiu num grupo (drop por status do SOCI, rollout da IA, retorno de ativo, empresa ativa onboarding x ongoing): ticket pelo banco, trilha do bot nos logs do load balancer, estado pelas rotas do bot, changelog do SOCI, veredito com links do processo, SOCI e log da Ultimate; aceita pergunta opcional
