INSERT INTO public.controle_guias
(id, id_empresa, id_guia, periodo_apuracao, imposto, valor_principal, valor_multa, valor_juros, valor_acrescimos, data_para_pagamento, data_criacao, data_atualizacao, status, id_arquivo, created_at, updated_at, sistema_origem, bucket_name, clock, cnpj)
VALUES(800000, 1, 8000000, 202604, 'PIS', 50.00, 10.00, 1.00, 1.00, '2026-04-14 11:35:15.866', '2026-04-14 11:35:15.866', '2026-04-14 11:35:15.866', 'PENDENTE', '1', '2026-04-14 11:35:15.866', null, null, NULL, NULL, NULL);

DO $$
DECLARE
    total_registros INTEGER := 10000; -- Defina aqui a quantidade de registros (N)
    i INTEGER;
    v_ano TEXT;
    v_mes TEXT;
BEGIN
    FOR i IN 2..total_registros LOOP
        -- Gera ano (2025-2026) e mês (01-12) aleatórios
        v_ano := (ARRAY['2025', '2026'])[floor(random() * 2 + 1)];
        v_mes := LPAD(floor(random() * 12 + 1)::text, 2, '0');

        INSERT INTO public.controle_guias (
            id_empresa, 
            id_guia, 
            periodo_apuracao, 
            imposto, 
            valor_principal, 
            valor_multa, 
            valor_juros, 
            valor_acrescimos, 
            data_para_pagamento, 
            data_criacao, 
            data_atualizacao, 
            status, 
            id_arquivo, 
            created_at, 
            sistema_origem, 
            cnpj
        )
        VALUES (
            1,                                           -- id_empresa
            (random() * 9000000000 + 1000000000)::bigint, -- id_guia: bigint aleatório de 10 dígitos
            (v_ano || v_mes)::integer,                   -- periodo_apuracao: ex. 202605
            (ARRAY['PIS', 'COFINS', 'ICMS', 'ISS'])[floor(random() * 4 + 1)], 
            (random() * 500 + 10)::numeric(15,2),        -- valor_principal
            (random() * 50)::numeric(15,2),              -- valor_multa
            (random() * 5)::numeric(15,2),               -- valor_juros
            0.00,
            NOW() + (i || ' days')::interval,
            NOW(),
            NOW(),
            'PENDENTE',
            i::text,
            NOW(),
            'CARGA_ALEATORIA',
            '12345678000199'
        );
    END LOOP;
END $$;

insert into public.flag_diagnostico_aumento_imposto (cnpj) values ('53620569000116')

DO $$
BEGIN
   FOR counter IN 1..4000 LOOP
      INSERT INTO public.diagnostico_aumento_imposto
      (motivo, resultado, id_guia, id_guia_referencia, created_at, id_empresa, cnpj, plano, contato, memoria_calculo_anexo_simples)
      VALUES('AUMENTO_FATURAMENTO', '{}', 1, 3, now(), 1, '53620569000117', 'EXPERTS', '{"nome": "Glener", "email": "glener.pizzolato@contabilizei.com.br", "telefone": "55996981032"}', '{}');
   END LOOP;
END;
$$;

DO $$
BEGIN
   FOR counter IN 1..50000 LOOP
      INSERT INTO public.diagnostico_aumento_imposto
      (
         motivo, resultado, id_guia, id_guia_referencia, 
         created_at, id_empresa, cnpj, plano, contato, 
         memoria_calculo_anexo_simples
      )
      VALUES(
         'AUMENTO_FATURAMENTO', 
         '{}', 
         8000000, 
         3, 
         now(), 
         1, 
         -- Gera um número aleatório de 14 dígitos e preenche com 0 à esquerda se necessário
         53620569000116, 
         'BASICO', 
         '{"nome": "Glener", "email": "glener.pizzolato@contabilizei.com.br", "telefone": "55996981032"}', 
         '{}'
      );
   END LOOP;
END;
$$;

delete from controle_notificacao









