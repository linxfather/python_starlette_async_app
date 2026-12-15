import time
import json
# unicorn
import uvicorn
# starlette 1
from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, JSONResponse, Response
from starlette.routing import Route
from starlette.requests import Request
# starlette 2
from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware


# CMD
## python3 -m src.examples.proto4

# Utils
def json_str(data) -> str:
    if isinstance(data, list) or isinstance(data, dict):
        return json.dumps(data, indent=2)
    return '{}'

# CMD
## python3 -m src.examples.proto4

# Routes
async def page_wellcome(req: Request) -> Response:
    return PlainTextResponse('page_wellcome - Hello')

async def write_session(req: Request) -> Response:
    ses = req.session
    ses["data_time"] = time.time()
    return JSONResponse(ses)

async def read_session(req: Request) -> Response:
    ses = req.session
    return JSONResponse(ses)

# APP
@asynccontextmanager # for "yield" usage inside async fn
async def starlette_lifespan(app: Starlette):
    print('lifespan startup')
    #await redis_init()
    yield
    print('lifespan shutdown')
    #await redis_close()

starlette_routes = [
    Route('/wellcome', page_wellcome),
    Route('/write_session', write_session),
    Route('/read_session', read_session),
]

starlette_middleware = [
    Middleware(
        SessionMiddleware,
        secret_key="bahreeS5 Ili3ohVo eeKooCh2",
        max_age=3600,
        https_only=False
    )
]

starlette_app = Starlette(
    debug=True,
    routes=starlette_routes,
    middleware=starlette_middleware,
    lifespan=starlette_lifespan
)

uvicorn.run(starlette_app, host="127.0.0.1", port=8000)
