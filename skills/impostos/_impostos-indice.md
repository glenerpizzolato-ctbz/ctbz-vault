# Impostos

Skills sobre os serviços de impostos da CTBZ (agrupamento de guias e suas notificações). Uma seção por contexto (a sub-pasta, que também é o prefixo do nome da skill) e uma linha por skill, com os assuntos que ela cobre.

## Testes (`tests/`)

- [test-grouping-notifications](tests/test-grouping-notifications/SKILL.md) — testes de regressão das notificações do microsservico-agrupamento-guias em DEV (e-mail, WhatsApp, diagnósticos Experts e BP, buscas das crons), com massa, checagem do contato de teste, disparo, verificação e limpeza
- [test-payslip-email](tests/test-payslip-email/SKILL.md) — regressão do e-mail de holerite da folha (function-email-holerites → html-to-pdf → email-service): config implantada em dev e prd, E2E em dev (caminho feliz, folha vazia, rajada de PDFs, DLQ) e saúde de prd desde o deploy, só leitura

## Análises (`analyses/`)

- [analyze-company-tax-notifications](analyses/analyze-company-tax-notifications/SKILL.md) — por que um CNPJ não recebeu a notificação do agrupamento (dia 15) ou a avulsa em cada competência, em prod (só leitura): grupo, guias, controle, WhatsApp ativo, task_scheduler do experts-service e plano no BigQuery, com a causa por mês

## Relatórios (`reports/`)

- [report-grouping-notifications](reports/report-grouping-notifications/SKILL.md) — relatório em prod (só leitura) das notificações do dia 15 por segmento (Experts SN, Experts LP, BP LP) e canal, com o que falta enviar, WhatsApp em trânsito, falhas e próxima cron; entrega texto, artefato e PDF
- [report-grouping-notifications-bq](reports/report-grouping-notifications-bq/SKILL.md) — o mesmo relatório pelo BigQuery (trusted do CDC, sem proxy), só no dia 16 (foto do fim do dia 15); segmento pelo `saude_empresa.empresa`, porque o `grupo_guia` do BQ não tem plano/regime
