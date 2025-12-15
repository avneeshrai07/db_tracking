import json
from typing import Literal, Any
import uuid

async def count_tokens(text: str) -> int:
    if not text:
        return 0
    tokens = (len(text) / 4.3)
    return int(tokens)



async def request_id_create():
    uuid_str = str(uuid.uuid4())
    return uuid_str


PayloadType = Literal[
    "string",
    "json_string",
    "dict",
    "list",
    "bytes",
    "unknown"
]

async def identify_payload_type(payload: Any) -> PayloadType:
    """
    Identify the payload instance/type for token handling
    """

    # 1️⃣ Native Python types
    if isinstance(payload, dict):
        return "dict"

    if isinstance(payload, list):
        return "list"

    if isinstance(payload, bytes):
        return "bytes"

    # 2️⃣ String handling
    if isinstance(payload, str):
        stripped = payload.strip()

        # Try to detect JSON string
        if (stripped.startswith("{") and stripped.endswith("}")) or \
           (stripped.startswith("[") and stripped.endswith("]")):
            try:
                json.loads(stripped)
                return "json_string"
            except json.JSONDecodeError:
                return "string"

        return "string"

    # 3️⃣ Fallback
    return "unknown"