import time
# utils
import json
from collections.abc import Mapping
# unicorn
import uvicorn
# starlette 1
from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, JSONResponse, Response
from starlette.routing import Route
from starlette.requests import Request

# CMD
## python3 -m src.examples.proto5

# Utils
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

# CMD
## python3 -m src.examples.proto3

# Routes
async def page_wellcome(req: Request) -> Response:
    return PlainTextResponse('page_wellcome - Hello')

# http://127.0.0.1:8000/read_get_query
# http://127.0.0.1:8000/read_get_query?g=1&p=2&i=3
# http://127.0.0.1:8000/read_get_query/hello?g=1&p=2&i=3
async def read_get_query(req: Request) -> Response:
    print(req.url.path)
    print(req.url.query)
    print(req.path_params)
    return PlainTextResponse('OK')

async def read_post(req: Request) -> Response:
    str_data = None
    form_data = None
    json_data = None
    #
    str_data = (await req.body()).decode('utf-8')
    #
    try:
        form_data = await req.form()
        #print('form_data hello = ', form_data.get('hello'), type(form_data.get('hello')))
        form_data_hello = form_data['hello']
        print('form_data_hello', form_data_hello)
        print('form_data_hello as json', json_str(form_data))
    except Exception as e:
        print('form_data e', type(e))
    #
    try:
        json_data = await req.json()
    except Exception as e:
        print('json_data e', type(e))
    #
    print('form_data', form_data)
    print('json_data', json_data)
    print('str_data', str_data)
    return PlainTextResponse('OK')

# APP
@asynccontextmanager # for "yield" usage inside async fn
async def starlette_lifespan(app: Starlette):
    print('lifespan startup')
    yield
    print('lifespan shutdown')

starlette_routes = [
    Route('/wellcome', page_wellcome),
    Route('/read_get_query/{param1}', read_get_query, methods=["GET"]),
    Route('/read_post', read_post, methods=["POST"]),
]


starlette_app = Starlette(
    debug=False,
    routes=starlette_routes,
    lifespan=starlette_lifespan
)

uvicorn.run(starlette_app, host="127.0.0.1", port=8000)
