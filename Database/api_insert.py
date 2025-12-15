from Database.connect import db_manager
from Database.db_helpers import count_tokens, request_id_create, identify_payload_type
import uuid
import datetime
import traceback




async def test_api_insertions(
    service_name,
    http_method,
    endpoint_path,
    source,
    target,
    user_id,
    payload
):
    pool = await db_manager.get_pool()

    now = datetime.datetime.now()
    req_date = now.date()
    req_time = now.time().replace(microsecond=0)
    request_id = await request_id_create()
    input_format = await identify_payload_type(payload)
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
                        "api",
                        service_name
                    )
                except Exception as e:
                    print("❌ Failed inserting into services")
                    traceback.print_exc()
                    raise

                # 4️⃣ INSERT → services_api
                try:
                    await conn.execute(
                        """
                        INSERT INTO services_api (
                            request_id, endpoint_path, http_method, input_format, payload
                        )
                        VALUES ($1, $2, $3, $4, $5)
                        """,
                        request_id,
                        endpoint_path,
                        http_method,
                        input_format,
                        str(payload)
                    )
                except Exception as e:
                    print("❌ Failed inserting into services_api")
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






