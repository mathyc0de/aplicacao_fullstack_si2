-- O usuário "app" só existe no Postgres local (docker-compose). No Neon o dono
-- do banco já tem todas as permissões, então os GRANTs são pulados.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app') THEN
        GRANT SELECT ON ALL TABLES IN SCHEMA public TO app;
        GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app;
    END IF;
END
$$;
