INSERT INTO public.controle_guias
(id, id_empresa, id_guia, periodo_apuracao, imposto, valor_principal, valor_multa, valor_juros, valor_acrescimos, data_para_pagamento, data_criacao, data_atualizacao, status, id_arquivo, created_at, updated_at, sistema_origem, bucket_name, clock, cnpj)
VALUES(3, 1, 1, 202603, 'TESTE', 50.00, 10.00, 1.00, 1.00, '2026-04-14 11:35:15.866', '2026-04-14 11:35:15.866', '2026-04-14 11:35:15.866', '', '1', '2026-04-14 11:35:15.866', NULL, NULL, NULL, NULL, NULL);


DO $$
BEGIN
   FOR counter IN 1..1000 LOOP
      INSERT INTO public.diagnostico_aumento_imposto
      (motivo, resultado, id_guia, id_guia_referencia, created_at, id_empresa, cnpj, plano, contato, memoria_calculo_anexo_simples)
      VALUES('', '{}', 3, 3, now(), 1, '53620569000117', 'BASICO', '{}', '{}');
   END LOOP;
END;
$$;

select count(*) from diagnostico_aumento_imposto dai

DO $$
BEGIN
   FOR counter IN 1..5000 LOOP
      INSERT INTO public.diagnostico_aumento_imposto
      (motivo, resultado, id_guia, id_guia_referencia, created_at, id_empresa, cnpj, plano, contato, memoria_calculo_anexo_simples)
      VALUES('', '{}', 3, 3, '2026-01-01 00:00', 1, '53620569000116', 'BASICO', '{}', '{}');
   END LOOP;
END;
$$;


select * from controle_notificacao

INSERT INTO public.diagnostico_aumento_imposto
      (motivo, resultado, id_guia, id_guia_referencia, created_at, id_empresa, cnpj, plano, contato, memoria_calculo_anexo_simples)
      VALUES('', '{}', 3, 3, now(), 1, '5', 'BASICO', '{"nome": "Glener", "email": "glener.pizzolato@contabilizei.com.br", "celular": "55996981032"}', '{}');


select * from diagnostico_aumento_imposto d


EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT d.*
FROM diagnostico_aumento_imposto d
JOIN controle_guias cg ON cg.id_guia = d.id_guia
WHERE d.plano not LIKE 'EXPERT%'
  and d.created_at > '2026-04-17 00:00'
  AND cg.periodo_apuracao = 202603
and not exists(
	select 1 from controle_notificacao cn
	where cn.diagnostico_aumento_imposto_id = d.id
)


