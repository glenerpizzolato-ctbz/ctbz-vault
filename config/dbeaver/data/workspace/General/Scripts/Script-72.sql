SELECT nspname AS schema_name,
       nspacl  AS permissoes
FROM pg_namespace
WHERE nspname = 'public';