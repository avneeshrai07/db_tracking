import asyncio
import asyncpg
import os
import random
import logging
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

class DatabaseManager:
    def __init__(self):
        self._db_pool: Optional[asyncpg.pool.Pool] = None
        self._pool_create_lock = asyncio.Lock()

    async def _ensure_env(self):
        required_env_vars = ["DATABASE_URL"]
        for var in required_env_vars:
            if not os.getenv(var):
                #logger.error(f"{var} is not set in env")
                raise RuntimeError(f"{var} is not set in env")

    async def _is_pool_alive(self, pool: Optional[asyncpg.pool.Pool]) -> bool:
        """Actively check pool by acquiring a connection and pinging the DB."""
        if pool is None:
            #logger.debug("Pool is None")
            return False
        try:
            async with pool.acquire() as conn:
                await conn.execute("SELECT 1;")
            print("Pool health check OK")
            return True
        except Exception as e:
            #logger.warning("Pool health check failed: %s", e)
            return False

    async def get_pool(self) -> Optional[asyncpg.pool.Pool]:
        """
        Get or create a singleton database connection POOL.
        Returns the existing pool if alive, creates a new one if needed.
        """
        await self._ensure_env()

        # Fast path if pool already exists and is healthy
        if self._db_pool is not None and await self._is_pool_alive(self._db_pool):
            print("Reusing existing DB pool")
            return self._db_pool

        # Creation path guarded by lock
        async with self._pool_create_lock:
            # Double-check inside lock
            if self._db_pool is not None and await self._is_pool_alive(self._db_pool):
                print("Reusing existing DB pool (post-lock)")
                return self._db_pool

            try:
                print("Creating new DB pool…")

                db_url = os.getenv("DATABASE_URL")  # read fresh
                print("DATABASE_URL present:", bool(db_url))

                self._db_pool = await asyncpg.create_pool(
                    db_url,
                    min_size=2,
                    max_size=20,
                    statement_cache_size=1000,
                    timeout=10.0,
                )

                print("New DB pool established")
                
                return self._db_pool

            except Exception as e:
                print("DB pool creation failed:", repr(e))  # IMPORTANT
                self._db_pool = None
                return None

    async def wait_for_connection_pool(self, max_retries: int = 5, initial_delay: float = 1.0, backoff_factor: float = 2.0, max_delay: float = 30.0) -> asyncpg.pool.Pool:
        """
        Repeatedly attempt to create a healthy DB pool with exponential backoff + jitter.
        """
        await self._ensure_env()
        delay = initial_delay

        for attempt in range(1, max_retries + 1):
            # print("Attempt %d/%d to create DB pool", attempt, max_retries)

            pool = await self.get_pool()
            if pool is not None and await self._is_pool_alive(pool):
                print("Database connection POOL established.")
                return pool

            sleep_base = min(delay, max_delay)
            jitter = random.uniform(0, sleep_base * 0.1)
            total_sleep = sleep_base + jitter
            print("Retrying in %.2f seconds… (backoff factor=%.1f)", total_sleep, backoff_factor)
            await asyncio.sleep(total_sleep)
            delay *= backoff_factor

        msg = f"Could not create a database connection pool after {max_retries} attempts."
        #logger.error(msg)
        raise ConnectionError(msg)

    async def close_pool(self) -> None:
        """Close the DB pool if open."""
        async with self._pool_create_lock:
            if self._db_pool is not None:
                try:
                    print("Closing DB pool...")
                    await self._db_pool.close()
                    self._db_pool = None
                    print("DB pool closed successfully.")
                except Exception as e:
                    print("ERROR")
                    #logger.warning("Failed to close      DB pool: %s", e)
        

    async def lifespan(self, app: FastAPI):
        # Startup: Initialize the pool when the app starts
        print("Initializing database pool at startup...")
        await self.wait_for_connection_pool()

        # Shutdown: Close the pool when the app shuts down
        yield
        print("Closing database pool at shutdown...")
        await self.close_pool()


db_manager = DatabaseManager()