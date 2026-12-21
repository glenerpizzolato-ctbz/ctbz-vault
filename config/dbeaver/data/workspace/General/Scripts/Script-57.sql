select * from ticket_transbordo tt where tt.jira_ticket_id = 'NFEXP-267988'

select * from ticket_transbordo tt where tt.parent_ticket_id = 18680

select * from ticket_transbordo tt order by tt.created_at desc

select * from survey_csat_sent ss order by ss.created_at desc

select * from survey_csat_response sr order by sr.created_at desc

select * from survey_csat_template st

select * from task_scheduler ts order by ts.created_at desc

select * from task_scheduler ts where ts.is_sent is false