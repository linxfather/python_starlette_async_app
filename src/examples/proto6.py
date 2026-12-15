import time
# utils
import json
import pprint
from collections.abc import Mapping, Callable
# unicorn
import uvicorn
# starlette 1
from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, JSONResponse, Response
from starlette.routing import Route, Match
from starlette.requests import Request
# starlette 2
from starlette.types import Scope

# CMD
## python3 -m src.examples.proto6

# Utils
_pp = pprint.PrettyPrinter(indent=2, width=256)

def json_str(data) -> str:
    if isinstance(data, (list, dict)):
        return json.dumps(data, indent=2)
    if isinstance(data, (Mapping)):
        try:
            data = dict(data)
            return json.dumps(data, indent=2)
        finally:
            pass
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

def obj_to_str(obj):
    return _pp.pformat(obj)

# CMD
## python3 -m src.examples.proto6

# RawRoute

class RawRoute(Route):
    def __init__(
        self,
        raw_scope_fn: Callable[[Route, Scope], bool],
        *args,
        **kwargs
    ):
        self.raw_scope_fn = raw_scope_fn
        super().__init__('/__raw_route__', *args, **kwargs)

    def matches(self, scope: Scope) -> tuple[Match, Scope]:
        #print('RawRoute scope=', obj_to_str(scope))
        if (
            scope["type"] == "http" and
            self.raw_scope_fn(self, scope)
        ):
            child_scope = {"endpoint": self.endpoint, "path_params": {}}
            return Match.FULL, child_scope
        return Match.NONE, {}

# Routes
def raw1_scope(route: Route, scope: Scope) -> bool:
    url_path = scope['path'] # required
    method = scope['method'] # required
    # checking
    if method == 'GET' and url_path == '/raw1_image':
        return True
    return False

def raw1_fn(req: Request) -> Response:
    # image response manual
    file_path = 'src/examples/pic1.jpg'
    with open(file_path, "rb") as f:
        image_bytes = f.read()
        headers = {
            # custom headers
            "content-type": "image/jpeg",
            "x-image-source" : "from raw1_fn"
        }
        return Response(content=image_bytes, headers=headers)


def wellcome_before(req: Request) -> Response:
    return PlainTextResponse('wellcome_before - OK')

def wellcome_after(req: Request) -> Response:
    return PlainTextResponse('wellcome_after - OK')

# APP
@asynccontextmanager # for "yield" usage inside async fn
async def starlette_lifespan(app: Starlette):
    print('lifespan startup')
    yield
    print('lifespan shutdown')

starlette_routes = [
    Route('/wellcome_before', wellcome_before, methods=["GET"]),
    RawRoute(raw1_scope, raw1_fn),
    Route('/wellcome_after', wellcome_after, methods=["GET"])
]

starlette_app = Starlette(
    debug=False,
    routes=starlette_routes,
    lifespan=starlette_lifespan
)

uvicorn.run(starlette_app, host="127.0.0.1", port=8000)
