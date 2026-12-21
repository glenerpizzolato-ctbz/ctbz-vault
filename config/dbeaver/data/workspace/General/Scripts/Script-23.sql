select * from tickets t where t.custom_status='Resolvido'  
and t.organization_plano = 'expert_essencial' 
and t.sunshine_conversation_id is not null
and t.type = 'ticket'
order by t.updated_at desc limit 10
--order by t.created_at desc limit 10 --OBS: Não indexado, muito lento
--and t.created_at > '2026-02-23'


SELECT * from mensagem_ativa ma limit 5

select * from mensagem_ativa_template m where m.aplicacao_consumidora is not null