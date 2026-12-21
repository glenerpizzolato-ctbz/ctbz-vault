
--[postgres] ms_agrupamento_guias (i:atendimento-canais)(prd)
CREATE USER ms_agrupamento_guias WITH ENCRYPTED PASSWORD 'wU?KvL]#RsLw:uHz@7=6GMDeFNCk>2RZ';

CREATE DATABASE ms_agrupamento_guias;

GRANT CONNECT ON DATABASE ms_agrupamento_guias TO ms_agrupamento_guias;

GRANT CREATE ON SCHEMA public TO ms_agrupamento_guias;

SELECT current_database() AS banco_conectado, current_user AS usuario_atual;


SELECT nspname AS schema_name,
       nspacl  AS permissoes
FROM pg_namespace
WHERE nspname = 'public';

REVOKE ALL ON SCHEMA public FROM ms_agrupamento_guias;