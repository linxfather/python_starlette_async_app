# PET Projects only, no prod configuration

import redis.asyncio as redis
from src.project import project_ctx

def dbredis_init_sync():
    if not project_ctx.redis_pool:
        project_ctx.redis_pool = redis.Redis(
            host='127.0.0.1',
            port=6379,
            decode_responses=True, # "set" and "get" working with "str" as default
            max_connections=3,
        )
        print("OK: redis_init, pool open")

async def dbredis_close():
    if project_ctx.redis_pool:
        await project_ctx.redis_pool.aclose()
        project_ctx.redis_pool = None
