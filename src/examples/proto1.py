from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, Response
from starlette.routing import Route
from starlette.requests import Request


# CMD
## uvicorn src.examples.proto1:starlette_app
## uvicorn src.examples.proto1:starlette_app --port 8000


# for "yield" usage inside async fn
@asynccontextmanager
async def starlette_lifespan(app: Starlette):
    print('lifespan startup')
    yield
    print('lifespan shutdown')


async def page_wellcome(req: Request) -> Response:
    return PlainTextResponse('page_wellcome HELLO')


starlette_routes = [
    Route('/wellcome', page_wellcome)
]


starlette_app = Starlette(
    debug=True,
    routes=starlette_routes,
    lifespan=starlette_lifespan
)

