import time
import uvicorn
# starlette
from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, JSONResponse, Response, HTMLResponse
from starlette.routing import Route
from starlette.requests import Request
from starlette.types import Scope
from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware
#
from src.project import project_ctx
from src.config.routes import RawRoute
from src.config.dbpg import dbpg_init, dbpg_close
from src.config.dbredis import dbredis_init_sync, dbredis_close
from src.utils import json_dict, json_str
#

# routes - pages
def index_page(req: Request) -> Response:
    return HTMLResponse('<h1>Wellcome</h1>')

# routes - raw
def raw_image_scope(route: Route, scope: Scope) -> bool:
    return (
        scope['method'] == 'GET' and
        scope['path'] == '/raw_image'
    )

def raw_image_page(req: Request) -> Response:
    file_path = 'src/examples/pic1.jpg'
    with open(file_path, "rb") as f:
        image_bytes = f.read()
        headers = {
            "content-type": "image/jpeg"
        }
        return Response(content=image_bytes, headers=headers)

# routes - session
def write_session(req: Request) -> Response:
    ses = req.session
    ses["time"] = time.time()
    return JSONResponse(ses)

def read_session(req: Request) -> Response:
    ses = req.session
    return JSONResponse(ses)

# routes - redis
async def write_redis(req: Request) -> Response:
    redis_pool = project_ctx.redis_pool
    await redis_pool.set('test:starlette:app', json_str({
        "hello": "world",
        "time": time.time()
    }))
    return PlainTextResponse('OK')

async def read_redis(req: Request) -> Response:
    redis_pool = project_ctx.redis_pool
    data = await redis_pool.get('test:starlette:app')
    if data:
        data = json_dict(data)
    return JSONResponse(data)

# routes - pgsql
async def insert_passenger():
    pgdb_pool = project_ctx.pgdb_pool
    faker = project_ctx.faker
    rowid = None
    async with pgdb_pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "INSERT INTO passenger (name) VALUES (%s) RETURNING id",
                ["{} {}".format(faker.first_name(), faker.last_name())]
            )
            rowid = await cur.fetchone()
        await conn.commit()
    return rowid

async def select_random_passenger() -> dict | None:
    pgdb_pool = project_ctx.pgdb_pool
    async with pgdb_pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                """SELECT * FROM passenger
                OFFSET floor(random() * (SELECT COUNT(id) FROM passenger))
                LIMIT 1
                """
            )
            return await cur.fetchone()

async def db_insert_passenger(req: Request) -> Response:
    rowid = await insert_passenger()
    return JSONResponse(rowid)

async def db_select_random_passenger(req: Request) -> Response:
    row = await select_random_passenger()
    return JSONResponse(row)

# routes - POST DATA
def url_args_example(req: Request) -> Response:
    return PlainTextResponse(json_str({
        "url_args_example": '',
        "path_params": req.path_params,
        "query_params": req.url.query,
        "url_path": req.url.path
    }))

async def post_data_example(req: Request) -> Response:
    str_data = None
    form_data = None
    form_data_json = None
    json_data = None
    str_data = (await req.body()).decode('utf-8')
    content_type = req.headers.get('content-type')
    try:
        form_data = await req.form()
        form_data_json = dict(form_data)
    except Exception as e:
        print('form_data Exception', type(e))
    try:
        json_data = await req.json()
    except Exception as e:
        print('json_data Exception', type(e))
    return PlainTextResponse(json_str({
        "content_type": content_type,
        "str_data": str_data,
        "form_data": form_data_json,
        "json_data": json_data
    }))

# routes - Redirect
def redirect_example(req: Request) -> Response:
    return Response(status_code=303, headers={"location": "/"})

# routes - 404
def page_404(req: Request, exc) -> Response:
    return HTMLResponse("<h1>404 - Page not found</h1>", status_code=404)

#
starlette_routes = [
    Route('/', index_page, methods=["GET"]),
    RawRoute(raw_image_scope, raw_image_page), # full control route and response
    Route('/write_session', write_session, methods=["GET"]),
    Route('/read_session', read_session, methods=["GET"]),
    Route('/write_redis', write_redis, methods=["GET"]),
    Route('/read_redis', read_redis, methods=["GET"]),
    Route('/db_insert_passenger', db_insert_passenger, methods=["GET"]),
    Route('/db_select_random_passenger', db_select_random_passenger, methods=["GET"]),
    Route('/url_args_example/{arg1}/{arg2}', url_args_example, methods=["GET"]),
    Route('/post_data_example', post_data_example, methods=["POST"]),
    Route('/redirect_example', redirect_example)
]

# middleware + session
starlette_middleware = [
    Middleware(
        SessionMiddleware,
        secret_key=project_ctx.env['app_secret_key'],
        max_age=3600,
        https_only=False # True if needed
    )
]

# app
@asynccontextmanager
async def starlette_lifespan(app: Starlette):
    print('starlette startup')
    await dbpg_init()
    dbredis_init_sync()
    yield
    await dbpg_close()
    await dbredis_close()
    print('starlette shutdown')

starlette_app = Starlette(
    debug=False, # True if needed
    routes=starlette_routes,
    middleware=starlette_middleware,
    exception_handlers={
        404: page_404
    },
    lifespan=starlette_lifespan
)

# uvicorn
uvicorn.run(
    starlette_app,
    host="127.0.0.1",
    port=int(project_ctx.env["app_port1"])
)

