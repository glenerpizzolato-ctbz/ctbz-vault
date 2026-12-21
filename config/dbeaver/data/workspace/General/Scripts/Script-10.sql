select t.id, t.created_at , t.issue_key, t.metadata from ticket_jira t where t.project_key = 'NFEXP' and t.created_at > '2025-10-21 14:44' order by t.created_at desc


--select * from ticket_jira t where t.project_key = 'NFEXP' and t.created_at > '2025-10-16 10:45' and t.created_at < '2025-10-16 16:32' order by t.created_at desc

select * from ticket_jira t where t.issue_key = 'NFEXP-275035'

