select * from grupo_guia gg where gg.id_empresa = 5730671783837696 order by gg.created_at desc

--Voltar periodo_apuracao para 202602
--Voltar contato para {"nome": "Albert Gomes Junior", "email": "albertgjunior@yahoo.com", "telefone": "41995107640"}
--Alterar status para ERRO_GUIA_ALTERADA_RECORRENTE
select * from grupo_guia gg where gg.id = 558357



--Voltar status paara SUCESSO
select * from controle_notificacao cn where cn.grupo_guia_id = 558357