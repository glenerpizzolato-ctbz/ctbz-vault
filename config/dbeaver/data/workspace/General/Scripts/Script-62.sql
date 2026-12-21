INSERT INTO public.controle_guias
(id, id_empresa, id_guia, periodo_apuracao, imposto, valor_principal, valor_multa, valor_juros, valor_acrescimos, data_para_pagamento, data_criacao, data_atualizacao, status, id_arquivo, created_at, updated_at, sistema_origem, bucket_name, clock, cnpj)
VALUES(3, 1, 1, 202604, 'TESTE', 50.00, 10.00, 1.00, 1.00, '2026-04-14 11:35:15.866', '2026-04-14 11:35:15.866', '2026-04-14 11:35:15.866', '', '1', '2026-04-14 11:35:15.866', NULL, NULL, NULL, NULL, NULL);


DO $$
BEGIN
   FOR counter IN 1..5000 LOOP
      INSERT INTO public.diagnostico_aumento_imposto
      (motivo, resultado, id_guia, id_guia_referencia, created_at, id_empresa, cnpj, plano, contato, memoria_calculo_anexo_simples)
      VALUES('', '{}', 3, 3, now(), 1, '53620569000116', 'EXPERTS', '{}', '{}');
   END LOOP;
END;
$$;

DO $$
BEGIN
   FOR counter IN 1..500 LOOP
      INSERT INTO public.diagnostico_aumento_imposto
      (motivo, resultado, id_guia, id_guia_referencia, created_at, id_empresa, cnpj, plano, contato, memoria_calculo_anexo_simples)
      VALUES('', '{}', 3, 3, now(), 1, '53620569000116', 'BASICO', '{}', '{}');
   END LOOP;
END;
$$;