select * from flag_diagnostico_aumento_imposto fdai --where fdai.cnpj = '43868656000133'

select count(*) from flag_diagnostico_aumento_imposto fdai 

select * from controle_notificacao cn where cn.cnpj = '61769929000174' order by cn.created_at desc

select * from controle_notificacao cn where cn.grupo_guia_id = '585507' order by cn.created_at desc

select * from controle_notificacao cn where cn.external_id = '19059971617621728' order by cn.created_at desc

select * from grupo_guia gg order by gg.created_at desc

select distinct(dai.plano) from diagnostico_aumento_imposto dai 

select * from controle_guias cg where cg.id_empresa = 4749753228656640 order by cg.created_at desc

select * from controle_guias cg limit 5

select * from grupo_guia gg where gg.id_empresa = 4749753228656640 order by gg.periodo_apuracao desc limit 5

select * from controle_notificacao cn where cn.cnpj = '63031733000103' order by cn.created_at desc limit 5

select * from grupo_guia gg where gg.id = 609514




EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT
  gg.id, gg.created_at, gg.updated_at, gg.cnpj, gg.contato, gg.id_empresa, gg.path, gg.periodo_apuracao, gg.status,
  cn.grupo_guia_id, cn.id, cn.created_at, cn.updated_at, cn.celular, cn.cnpj, cn.controle_guia_id,
  cn.data_envio_notificacao, cn.diagnostico_aumento_imposto_id, cn.email, cn.external_id, cn.motivo,
  cn.nome_responsavel, cn.status
FROM public.grupo_guia gg
LEFT JOIN public.controle_notificacao cn
  ON cn.grupo_guia_id = gg.id
WHERE gg.id = 609514

EXPLAIN (ANALYZE, BUFFERS, VERBOSE)
SELECT
  igg.grupo_guia_id, igg.id, igg.created_at, igg.updated_at, igg.controle_guia_id,
  cg.id, cg.created_at, cg.updated_at, cg.bucket_name, cg.clock, cg.cnpj, cg.data_atualizacao, cg.data_criacao,
  cg.data_para_pagamento, cg.id_arquivo, cg.id_empresa, cg.id_guia, cg.imposto, cg.periodo_apuracao,
  cg.sistema_origem, cg.status, cg.valor_acrescimos
FROM public.item_grupo_guia igg
LEFT JOIN public.controle_guias cg
  ON cg.id = igg.controle_guia_id
WHERE igg.grupo_guia_id = 609514


CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_item_grupo_guia_grupo_guia_id
  ON public.item_grupo_guia (grupo_guia_id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_item_grupo_guia_controle_guia_id
  ON public.item_grupo_guia (controle_guia_id);

CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_controle_notificacao_grupo_guia_id
  ON public.controle_notificacao (grupo_guia_id);






SELECT plano, COUNT(*) 
FROM diagnostico_aumento_imposto 
GROUP BY plano 
ORDER BY COUNT(*) DESC;


--EMAIL #############################
--EMAIL esse mês com diagnóstico e sem
SELECT 
    status, 
    COUNT(*) AS total_por_status,
    SUM(CASE WHEN diagnostico_aumento_imposto_id IS NOT NULL AND status = 'SUCESSO' THEN 1 ELSE 0 END) AS total_com_diagnostico_sucesso
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'EMAIL' 
    AND cn.created_at > '2026-06-15 02:50'
GROUP BY status;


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
AND cn.created_at > '2026-06-15 08:50'
GROUP BY status;

--WHATSAPP esse mês com diagnóstico
select count(*) from controle_notificacao cn
where
cn.status = 'SUCESSO' and
cn.diagnostico_aumento_imposto_id is not null and
cn.tipo_notificacao = 'WHATSAPP' and
cn.created_at > '2026-06-15 08:50' 

--WHATSAPP JUNTANDO as 2 de cima
SELECT 
    status, 
    COUNT(*) AS total_por_status,
    SUM(CASE WHEN diagnostico_aumento_imposto_id IS NOT NULL AND status = 'SUCESSO' THEN 1 ELSE 0 END) AS total_com_diagnostico_sucesso
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' AND
    cn.created_at > '2026-06-15 08:50' 
GROUP BY status;

--WHATSAPP esse mês AGUARDANDO_NOTIFICACAO
SELECT
    COUNT(*)
FROM controle_notificacao cn 
WHERE 
    cn.tipo_notificacao = 'WHATSAPP' 
    AND cn.created_at > '2026-04-15 08:50'
    and cn.status = 'AGUARDANDO_NOTIFICACAO'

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
