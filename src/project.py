from dataclasses import dataclass
from dotenv import dotenv_values
from psycopg_pool import AsyncConnectionPool
import redis.asyncio as redis
from faker import Faker

@dataclass
class _ProjectCtx:
    pgdb_pool: AsyncConnectionPool | None = None
    redis_pool: redis.Redis | None = None
    env = dotenv_values(".env")
    faker = Faker()

project_ctx = _ProjectCtx()

