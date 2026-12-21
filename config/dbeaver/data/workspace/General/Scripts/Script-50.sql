select * from mensagem_ativa ma where ma.id_message_broker = '19536349940297401'

select * from mensagem_ativa ma where (ma.destino = '+5531973564062' or ma.destino_final  = '+5531973564062') and ma.doc_valor = '62667255000160' order by ma.criado_em desc

select * from mensagem_ativa ma where ma.id = 3108674

select * from mensagem_ativa_status mas where mas.id_mensagem = 3227173 order by mas.created_at desc

select * from tickets t 
where 
	t.organization_cnpj = '66440468000105' and
	t.requester_phone in ('+5527988044945') and
	t.status not in ('fechado', 'resolvido', 'closed', 'solved') and
	t.via = 'WhatsApp' and
	t.updated_at < '2026-04-01 00:00'
order by t.created_at desc

select * from tickets t where t.id = 28116932



SELECT COUNT(*)
FROM mensagem_ativa ma
WHERE ma.retentativas > 200
  AND ma.atualizado_em > '2026-04-01 00:00'
  AND ma.doc_valor IN (
      SELECT t.organization_cnpj
      FROM tickets t
      WHERE t.status = 'closed'
      and t.updated_at < '2026-04-01 00:00'
  );


-- Conversa paralela
-- email
-- E-mail
-- Formulário web   (Novo ticket caminho feliz)
-- Ticket fechado (Ticket de acompanhamento)
SELECT t.via from tickets t where 
t.via <> 'any_channel' and t.via <> 'WhatsApp' and t.via <> 'Serviço web'  and t.via <> 'chat' and t.via <> 'Chat' and t.via <> 'Conversa paralela' and t.via <> 'email'
and t.via <> 'api' and t.via <> 'Chamada (realizada)' and t.via <> 'Chamada (recebida)' and t.via <> 'E-mail' and t.via <> 'Formulário web' and t.via <> 'Integração da telefonia: chamada (realizada)'
and t.via <> 'Mensagem direta da X Corp' and t.via <> 'Mensagens' and t.via <> 'facebook' and t.via <> 'Integração da telefonia: chamada (recebida)'
and t.via <> 'native_messaging' and t.via <> 'Messaging' and t.via <> 'mobile' and t.via <> 'servico_web' and t.via <> 'Serviço Web' and t.via <> 'Sunshine Conversations API'
and t.via <> 'Ticket fechado' and t.via <> 'twitter' and t.via <> 'voice' and t.via <> 'web' and t.via <> 'Correio de voz' and t.via <> 'Web Widget'
and t.via <> 'whatsapp' and t.via <> 'X Corp'
limit 5000



select * from mensagem_ativa_template mt where mt.categoria = 'MARKETING'v



