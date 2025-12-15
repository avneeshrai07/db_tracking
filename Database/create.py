from Database.connect import db_manager

async def create_table():
    CREATE_DB_TRACKING = """
    CREATE EXTENSION IF NOT EXISTS pgcrypto;

    CREATE TABLE IF NOT EXISTS requests (
        request_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        service_name TEXT,
        user_id UUID,
        source VARCHAR(100),
        target VARCHAR(100),
        request_date DATE NOT NULL,
        request_time TIME NOT NULL
    );

    CREATE TABLE IF NOT EXISTS request_users (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        request_id UUID NOT NULL,
        user_id UUID NOT NULL
    );

    CREATE TABLE IF NOT EXISTS services (
        service_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        request_id UUID NOT NULL,
        service_type TEXT NOT NULL,
        service_name TEXT
    );

    CREATE TABLE IF NOT EXISTS service_models (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        request_id UUID NOT NULL,
        model_name TEXT NOT NULL,
        prompt TEXT NOT NULL,
        token_size VARCHAR(100)
    );

    CREATE TABLE IF NOT EXISTS services_api (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        request_id UUID NOT NULL,
        endpoint_path TEXT,
        http_method TEXT,
        input_format TEXT,
        payload TEXT
    );
    """

    try:
        pool = await db_manager.get_pool()

        async with pool.acquire() as conn:
            # 1️⃣ Connection proof
            await conn.execute("SELECT 1;")

            # 2️⃣ Create tables
            await conn.execute(CREATE_DB_TRACKING)

        return {"connected": True, "tables_created": True}

    except Exception as e:
        return {"connected": False, "error": str(e)}

