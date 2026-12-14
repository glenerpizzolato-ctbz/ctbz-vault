# WhatsApp

Skills que mexem nos templates e na WABA do WhatsApp na Meta (Graph API) e nos bancos do atendimento-zendesk. Uma linha por skill, com os assuntos que ela cobre.

- [clean-meta-templates](clean-meta-templates/SKILL.md) — remove templates da WABA `200488796490155` (dividida por dev e prd) pela rotina segura: plano cruzando Meta x bancos (escopos `dev-only` e `prd-inactive`), backup dos components, publicação no tópico `atendimento-zendesk.p2p.whatsapp-template-inativado` com trava contra ids de prd e validação na Meta, no banco e nos logs do worker
