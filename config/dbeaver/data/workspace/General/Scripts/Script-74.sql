SELECT 'controle_guias' AS tabela, COUNT(*) AS total FROM controle_guias
UNION ALL
SELECT 'controle_notificacao', COUNT(*) FROM controle_notificacao
UNION ALL
SELECT 'diagnostico_aumento_imposto', COUNT(*) FROM diagnostico_aumento_imposto
UNION ALL
SELECT 'flag_diagnostico_aumento_imposto', COUNT(*) FROM flag_diagnostico_aumento_imposto
UNION ALL
SELECT 'grupo_guia', COUNT(*) FROM grupo_guia
UNION ALL
SELECT 'historico_processamento_grupo_guia', COUNT(*) FROM historico_processamento_grupo_guia
UNION ALL
SELECT 'item_grupo_guia', COUNT(*) FROM item_grupo_guia;

select * from controle_guias cg order by cg.created_at desc limit 1000