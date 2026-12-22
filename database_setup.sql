-- Dorothy AI Usage Database
-- Version 1.0

CREATE TABLE IF NOT EXISTS public.dorothy_usage (
    user_id TEXT NOT NULL,
    month_key DATE NOT NULL,
    messages_used INTEGER NOT NULL DEFAULT 0,
    cost_ticks BIGINT NOT NULL DEFAULT 0,

    PRIMARY KEY (user_id, month_key),

    CONSTRAINT messages_nonnegative
        CHECK (messages_used >= 0),

    CONSTRAINT cost_nonnegative
        CHECK (cost_ticks >= 0)
);

-- Protect usage records from public access.

ALTER TABLE public.dorothy_usage
ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON public.dorothy_usage
FROM PUBLIC, anon, authenticated;

GRANT SELECT, INSERT, UPDATE
ON public.dorothy_usage
TO service_role;


-- Atomically reserve one AI request.
-- Enforces individual and global monthly quotas.

CREATE OR REPLACE FUNCTION public.dorothy_reserve(
    p_user_id TEXT,
    p_month DATE,
    p_user_limit INTEGER,
    p_global_limit INTEGER
)
RETURNS BOOLEAN
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
DECLARE
    user_count INTEGER;
    global_count INTEGER;
BEGIN

    IF p_user_id IS NULL
       OR p_user_id = ''
       OR p_user_id = '__global__'
       OR p_user_limit < 1
       OR p_global_limit < 1 THEN
        RETURN FALSE;
    END IF;

    -- Serialize quota changes for the same month.

    PERFORM pg_advisory_xact_lock(
        hashtext('dorothy_usage_' || p_month::TEXT)
    );

    INSERT INTO public.dorothy_usage (
        user_id,
        month_key
    )
    VALUES (
        p_user_id,
        p_month
    )
    ON CONFLICT DO NOTHING;

    INSERT INTO public.dorothy_usage (
        user_id,
        month_key
    )
    VALUES (
        '__global__',
        p_month
    )
    ON CONFLICT DO NOTHING;

    SELECT messages_used
    INTO user_count
    FROM public.dorothy_usage
    WHERE user_id = p_user_id
    AND month_key = p_month;

    SELECT messages_used
    INTO global_count
    FROM public.dorothy_usage
    WHERE user_id = '__global__'
    AND month_key = p_month;

    IF user_count >= p_user_limit
       OR global_count >= p_global_limit THEN
        RETURN FALSE;
    END IF;

    UPDATE public.dorothy_usage
    SET messages_used = messages_used + 1
    WHERE user_id IN (
        p_user_id,
        '__global__'
    )
    AND month_key = p_month;

    RETURN TRUE;
END;
$$;


-- Record the actual cost of an AI request.

CREATE OR REPLACE FUNCTION public.dorothy_record_cost(
    p_user_id TEXT,
    p_month DATE,
    p_ticks BIGINT
)
RETURNS VOID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN

    IF p_ticks IS NULL OR p_ticks < 0 THEN
        RAISE EXCEPTION 'Invalid cost';
    END IF;

    UPDATE public.dorothy_usage
    SET cost_ticks = cost_ticks + p_ticks
    WHERE user_id = p_user_id
    AND month_key = p_month;

    UPDATE public.dorothy_usage
    SET cost_ticks = cost_ticks + p_ticks
    WHERE user_id = '__global__'
    AND month_key = p_month;

END;
$$;


-- Restrict usage functions to trusted server calls.

REVOKE ALL ON FUNCTION
public.dorothy_reserve(
    TEXT,
    DATE,
    INTEGER,
    INTEGER
)
FROM PUBLIC, anon, authenticated;

REVOKE ALL ON FUNCTION
public.dorothy_record_cost(
    TEXT,
    DATE,
    BIGINT
)
FROM PUBLIC, anon, authenticated;

GRANT EXECUTE ON FUNCTION
public.dorothy_reserve(
    TEXT,
    DATE,
    INTEGER,
    INTEGER
)
TO service_role;

GRANT EXECUTE ON FUNCTION
public.dorothy_record_cost(
    TEXT,
    DATE,
    BIGINT
)
TO service_role;
