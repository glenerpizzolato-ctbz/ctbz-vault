SELECT 
    r.rolname AS usuario,
    g.rolname AS grupo_ou_funcao_herdada
FROM 
    pg_auth_members m
JOIN 
    pg_roles r ON m.member = r.oid
JOIN 
    pg_roles g ON m.roleid = g.oid
WHERE 
    r.rolname ILIKE '%ingestor%';