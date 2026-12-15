import time
# unicorn
import uvicorn
# starlette
from contextlib import asynccontextmanager
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, JSONResponse, Response
from starlette.routing import Route
from starlette.requests import Request
# PGSQL
from psycopg_pool import AsyncConnectionPool


# CMD
## python3 -m src.examples.proto2
proto_venv = {
    "pguser": "admin2",
    "pgpassw": "admin2_password",
    "pgdbname": "db_airline"
}

pgsql_pool: AsyncConnectionPool | None = None

async def pgsql_init():
    global pgsql_pool
    if not pgsql_pool:
        pgsql_pool = AsyncConnectionPool(
            conninfo = "postgresql://{}:{}@127.0.0.1:5432/{}".format(
                proto_venv["pguser"],
                proto_venv["pgpassw"],
                proto_venv["pgdbname"]
            ),
            min_size=2,
            max_size=10,
            open=False
        )
        ## Freeze on open, cant fix it
        await pgsql_pool.open(wait=True)
        print("pgsql_pool OPEN")


async def pgsql_close():
    global pgsql_pool
    if pgsql_pool:
        await pgsql_pool.close()
        pgsql_pool = None
        print("pgsql_pool CLOSE")


async def insert_passenger():
    async with pgsql_pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "INSERT INTO passenger (name) VALUES (%s)",
                [ "name_{}".format(time.time()) ]
            )
        await conn.commit()


async def select_random_passenger() -> dict | None:
    async with pgsql_pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                """SELECT * FROM passenger
                OFFSET floor(random() * (SELECT COUNT(id) FROM passenger))
                LIMIT 1
                """
            )
            return await cur.fetchone()


# for "yield" usage inside async fn
@asynccontextmanager
async def starlette_lifespan(app: Starlette):
    print('lifespan startup')
    await pgsql_init()
    yield
    print('lifespan shutdown')
    await pgsql_close()


async def page_wellcome(req: Request) -> Response:
    return PlainTextResponse('page_wellcome HELLO')


async def api_insert_passenger(req: Request) -> Response:
    await insert_passenger()
    return PlainTextResponse('OK')


async def api_select_random_passenger(req: Request) -> Response:
    row = await select_random_passenger()
    return JSONResponse(row)


starlette_routes = [
    Route('/wellcome', page_wellcome),
    Route('/api/insert_passenger', api_insert_passenger),
    Route('/api/select_random_passenger', api_select_random_passenger),
]

starlette_app = Starlette(
    debug=True,
    routes=starlette_routes,
    lifespan=starlette_lifespan
)

uvicorn.run(starlette_app, host="127.0.0.1", port=8000)
