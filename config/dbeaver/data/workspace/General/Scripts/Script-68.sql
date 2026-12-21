SELECT nspname AS schema_name,
       nspacl  AS permissoes
FROM pg_namespace
WHERE nspname = 'public';

SELECT current_database() AS banco_conectado, current_user AS usuario_atual;