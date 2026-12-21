select * from controle_notificacao cn where cn.grupo_guia_id = 71795

select * from controle_notificacao cn where cn.cnpj = '07168967000126'

select * from grupo_guia gg where gg.id = 71795

select * from flag_diagnostico_aumento_imposto fdai where fdai.cnpj = '07168967000126'

select * from diagnostico_aumento_imposto dai where dai.id = 2

select * from diagnostico_aumento_imposto dai where dai.plano not like 'EXPERT%'

select * from controle_guias cg where cg.id_guia = 5757820599271424





--EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)