-- Usa a forma com dicionário explícito para não depender do search_path,
-- já que a função alimenta uma coluna GENERATED e índices de expressão.
CREATE OR REPLACE FUNCTION normalize_nome(valor TEXT)
RETURNS TEXT
LANGUAGE sql
IMMUTABLE
STRICT
PARALLEL SAFE
AS $$
    SELECT regexp_replace(
        upper(public.unaccent('public.unaccent'::regdictionary, trim(valor))),
        '\s+', ' ', 'g'
    );
$$;
