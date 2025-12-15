
from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi import Body
from fastapi.middleware.cors import CORSMiddleware

import psycopg2
import json
import os
from dotenv import load_dotenv
from typing import List, Optional, Dict, Any
import asyncio
# Load environment variables
load_dotenv()

from Database.connect import db_manager
from Database.create import create_table
from Database.llm_insert import test_llm_insertions
from Database.api_insert import test_api_insertions
app = FastAPI(lifespan=db_manager.lifespan)

dict_payload = {
  "user_id": "12345",
  "action": "summarize"
}

json_payload = {"user_id":"12345","action":"summarize"}

string_payload = "Generate a short summary."

async def test_function():
    await create_table()
    # await test_llm_insertions("GPT", "4.1 nano", "db_tacking", "database", "3f0c7c8a-6e2e-4b1e-9c41-8c5c5a2d0a3e", "insert in db")
    await test_api_insertions("Unipile", "GET", "user_profile",  "db_tacking", "database", "3f0c7c8a-6e2e-4b1e-9c41-8c5c5a2d0a3e", json_payload)
    # pool = await db_manager.get_pool()
    # await test_insertions()
    # await db_manager.close_pool()

if __name__ == "__main__":
    asyncio.run(test_function())