select * from tickets t where t.organization_cnpj = '12996446000105' order by t.created_at desc

--18536 NÃO deve ser enviado para sync
--18517 DEVE ser enviado para sync

select t.id, t.created_at, t.status, t.via, t.requester_phone from tickets t 
where 
	t.organization_cnpj = '12996446000105' and 
	t.status not in ('fechado', 'resolvido', 'closed', 'solved') and
	t.via = 'WhatsApp'


select * from mensagem_ativa ma where ma.id_message_broker = '19830234908250350'

select * from mensagem_ativa ma where ma.template = 'test_componentes_ricos_16'

select * from tickets t where t.id = 18706

select * from mensagem_ativa_template mt where mt.nome = 'test_componentes_ricos_7'

select * from mensagem_ativa_template mt where mt.nome like 'test_componentes_ricos_%'

select * from mensagem_ativa_template mt where mt.nome like '%rico%'

select * from mensagem_ativa_template mt

select * from mensagem_ativa ma where ma.destino = '+5555996981032' and ma.doc_valor = '12996446000105' order by ma.criado_em desc



