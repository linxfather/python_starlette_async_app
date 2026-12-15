import time
import json
# unicorn
import uvicorn
# starlette
from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, JSONResponse, Response
from starlette.routing import Route
from starlette.requests import Request
# Redis
import redis.asyncio as redis

# CMD
## python3 -m src.examples.proto3

# Utils

def json_str(data) -> str:
    if isinstance(data, list) or isinstance(data, dict):
        return json.dumps(data, indent=2)
    return '{}'

def json_dict(data_str) -> dict:
    result = None
    if isinstance(data_str, str):
        try:
            result = json.loads(data_str)
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            return {}
    return {}

# CMD
## python3 -m src.examples.proto3

# Redis
redis_pool: redis.Redis | None = None

async def redis_init():
    global redis_pool
    if not redis_pool:
        redis_pool = redis.Redis(
            host='127.0.0.1',
            port=6379, 
            decode_responses=True, # "set" and "get" working with "str" as default
            max_connections=3,
        )

async def redis_close():
    global redis_pool
    if redis_pool:
        redis_pool.aclose()
        redis_pool = None

# Routes
async def page_wellcome(req: Request) -> Response:
    return PlainTextResponse('page_wellcome - Hello')

async def write_to_redis(req: Request) -> Response:
    await redis_pool.set('test:v:1', json_str({
        "hello": "world",
        "time": time.time()
    }))
    return PlainTextResponse('OK')

async def read_from_redis(req: Request) -> Response:
    data = await redis_pool.get('test:v:1')
    if data:
        data = json_dict(data)
    return JSONResponse(data)

# APP
@asynccontextmanager # for "yield" usage inside async fn
async def starlette_lifespan(app: Starlette):
    print('lifespan startup')
    await redis_init()
    yield
    print('lifespan shutdown')
    await redis_close()

starlette_routes = [
    Route('/wellcome', page_wellcome),
    Route('/api/write_to_redis', write_to_redis),
    Route('/api/read_from_redis', read_from_redis),
]

starlette_app = Starlette(
    debug=True,
    routes=starlette_routes,
    lifespan=starlette_lifespan
)

uvicorn.run(starlette_app, host="127.0.0.1", port=8000)
