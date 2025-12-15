from Database.connect import db_manager
from Database.db_helpers import count_tokens, request_id_create
import uuid
import datetime
import traceback




async def test_llm_insertions(
    service_name,
    model_name,
    source,
    target,
    user_id,
    prompt
):
    pool = await db_manager.get_pool()

    now = datetime.datetime.now()
    req_date = now.date()
    req_time = now.time().replace(microsecond=0)
    request_id = await request_id_create()
    token_size = await count_tokens(prompt)
    async with pool.acquire() as conn:

        try:
            async with conn.transaction():

                # 1️⃣ INSERT → requests
                try:
                    await conn.execute(
                        """
                        INSERT INTO requests (
                            request_id, service_name, user_id,
                            source, target, request_date, request_time
                        )
                        VALUES ($1, $2, $3, $4, $5, $6, $7)
                        """,
                        request_id,
                        service_name,
                        user_id,
                        source,
                        target,
                        req_date,
                        req_time
                    )
                except Exception as e:
                    print("❌ Failed inserting into requests")
                    traceback.print_exc()
                    raise

                # 2️⃣ INSERT → request_users
                try:
                    await conn.execute(
                        """
                        INSERT INTO request_users (request_id, user_id)
                        VALUES ($1, $2)
                        """,
                        request_id,
                        user_id
                    )
                except Exception as e:
                    print("❌ Failed inserting into request_users")
                    traceback.print_exc()
                    raise

                # 3️⃣ INSERT → services
                try:
                    await conn.execute(
                        """
                        INSERT INTO services (
                            request_id, service_type, service_name
                        )
                        VALUES ($1, $2, $3)
                        """,
                        request_id,
                        "llm",
                        service_name
                    )
                except Exception as e:
                    print("❌ Failed inserting into services")
                    traceback.print_exc()
                    raise

                # 4️⃣ INSERT → service_models
                try:
                    await conn.execute(
                        """
                        INSERT INTO service_models (
                            request_id, model_name, prompt, token_size
                        )
                        VALUES ($1, $2, $3, $4)
                        """,
                        request_id,
                        model_name,
                        prompt,
                        str(token_size)
                    )
                except Exception as e:
                    print("❌ Failed inserting into service_models")
                    traceback.print_exc()
                    raise
                
                return {
                    "success": True,
                    "request_id": str(request_id)
                }

        except Exception as e:
            # ❌ ANY failure → automatic rollback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e),
                "request_id": str(request_id)
            }






