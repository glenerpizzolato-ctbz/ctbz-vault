SELECT id_empresa, periodo_apuracao, COUNT(*) AS total
FROM controle_guias
WHERE imposto = 'SIMPLES'
  AND status != 'CANCELADA'
GROUP BY id_empresa, periodo_apuracao
ORDER BY total DESC
LIMIT 5;



  

EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT *
FROM controle_guias
WHERE id_empresa = 5458697874243584
  AND imposto = 'SIMPLES'
  AND status NOT IN ('CANCELADA')
  AND periodo_apuracao = 202502
ORDER BY data_atualizacao DESC
LIMIT 1;


CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_controle_guias_empresa_imposto_periodo_atualizacao
    ON controle_guias (id_empresa, imposto, periodo_apuracao, data_atualizacao DESC);












