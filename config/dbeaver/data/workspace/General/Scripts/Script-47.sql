select * from flag_diagnostico_aumento_imposto fdai --where fdai.cnpj = '43868656000133'

select count(*) from flag_diagnostico_aumento_imposto fdai 

select * from controle_notificacao cn where cn.cnpj = '61769929000174' order by cn.created_at desc

select * from controle_notificacao cn where cn.grupo_guia_id = '585507' order by cn.created_at desc

select * from controle_notificacao cn where cn.external_id = '19059971617621728' order by cn.created_at desc

select distinct(dai.plano) from diagnostico_aumento_imposto dai 

SELECT plano, COUNT(*) 
FROM diagnostico_aumento_imposto 
GROUP BY plano 
ORDER BY COUNT(*) DESC;


--EMAIL #############################
--EMAIL esse mês total
SELECT 
    status, 
    COUNT(*) AS total
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'EMAIL' 
    AND cn.created_at > '2026-05-15 02:50'
GROUP BY status;

--EMAIL esse mês com diagnóstico
select count(*) from controle_notificacao cn 
where 
cn.status = 'SUCESSO' and
cn.diagnostico_aumento_imposto_id is not null and
cn.tipo_notificacao = 'EMAIL' and
cn.created_at > '2026-05-15 02:50'

--EMAIL total mês passado
select count(*) from controle_notificacao cn 
where 
cn.status = 'SUCESSO' and
cn.tipo_notificacao = 'EMAIL' and
cn.created_at > '2026-03-15 02:50' and
cn.created_at < '2026-04-15 02:50'


--WHATSAPP #############################
--WHATSAPP esse mês total status
SELECT 
    status, 
    COUNT(*) AS total
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' 
    AND cn.created_at > '2026-05-15 08:50'
GROUP BY status;

--WHATSAPP esse mês AGUARDANDO_NOTIFICACAO
SELECT
    COUNT(*)
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' 
    AND cn.created_at > '2026-04-15 08:50'
    and cn.status = 'AGUARDANDO_NOTIFICACAO'


--WHATSAPP esse mês com diagnóstico
select count(*) from controle_notificacao cn 
where 
cn.status = 'SUCESSO' and
cn.diagnostico_aumento_imposto_id is not null and
cn.tipo_notificacao = 'WHATSAPP' and
cn.created_at > '2026-04-15 08:50'

--WHATSAPP esse mês total motivo
SELECT 
    motivo, 
    COUNT(*) AS total
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' 
    AND cn.created_at > '2026-04-15 08:50'
GROUP BY motivo;


--WHATSAPP esse mês erros callback
select count(*) from controle_notificacao cn 
where 
cn.status = 'FALHA' and
cn.motivo = 'ERRO_CALLBACK_ENVIO_WHATSAPP' and
cn.tipo_notificacao = 'WHATSAPP' and
cn.created_at > '2026-04-15 08:50'

--WHATSAPP esse mês erros != callback
select * from controle_notificacao cn 
where 
cn.status = 'FALHA' and
cn.motivo <> 'ERRO_CALLBACK_ENVIO_WHATSAPP' and
cn.tipo_notificacao = 'WHATSAPP' and
cn.created_at > '2026-04-15 08:50'


--WHATSAPP Ativos com diagnostico BP
SELECT 
    status, 
    COUNT(*) AS total
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' 
    AND cn.created_at > '2026-05-15 15:40'
    AND cn.diagnostico_aumento_imposto_id is not NULL
GROUP BY status;

SELECT *
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' 
    AND cn.created_at > '2026-05-15 15:40'
    AND cn.diagnostico_aumento_imposto_id is not null
    and cn.status <> 'SUCESSO'
order by cn.created_at desc


--GRUPO_GUIA nenhuma notificação em que grupo_guia não tenha contato
SELECT gg.*
FROM grupo_guia gg
INNER JOIN controle_notificacao cn ON gg.id = cn.grupo_guia_id
WHERE gg.status = 'SUCESSO_AGRUPAMENTO'
  AND gg.contato IS NULL
  AND cn.created_at > '2026-04-15 08:50'
  




--CASO SEM TRACK DO QUE ACONTECEU, NO LIMBO AGUARDANDO_NOTIFICACAO
select * from controle_notificacao cn where cn.id = 1497172

select * from grupo_guia gg where gg.id = 575031

select * from controle_notificacao cn where cn.external_id = '19218735723430543'
