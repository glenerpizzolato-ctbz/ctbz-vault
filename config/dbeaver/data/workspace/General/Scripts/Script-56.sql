select * from ticket_transbordo tt where tt.organization_cnpj = '12996446000105' order by tt.created_at desc

select * from survey_csat_sent scs where scs.id = 337404

select * from survey_csat_sent scs where scs.cnpj = '12996446000105' order by scs.created_at desc

SELECT * FROM task_scheduler ts 
WHERE ts.topic NOT IN (
    'atendimento-zendesk.envio-whatsapp-ativo', 
    'functions.p2p.email-sender'
)
ORDER BY ts.created_at DESC;

SELECT * FROM task_scheduler ts where ts.topic = 'experts-service.p2p.csat-fup-sla-16h'

select * from task_scheduler ts where ts.is_sent is false order by ts.created_at desc


SELECT * FROM task_scheduler ts 
WHERE ts.is_sent is true and
ts.created_at < '2026-05-12'
ORDER BY ts.created_at DESC;

SELECT 
    topic, 
    COUNT(*) AS total
FROM task_scheduler ts 
WHERE 
    ts.is_sent IS FALSE 
    AND ts.created_at > '2026-04-30'
GROUP BY 
    topic
ORDER BY 
    total DESC;

select * from task_scheduler ts where ts.cnpj = '28153999000128' order by ts.created_at desc


