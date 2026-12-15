# PET Projects only, no prod configuration

from psycopg_pool import AsyncConnectionPool
from src.project import project_ctx

_dbpg_init_lock = False

async def dbpg_init():
    global _dbpg_init_lock
    if not _dbpg_init_lock and not project_ctx.pgdb_pool:
        _dbpg_init_lock = True
        new_pool = AsyncConnectionPool(
            conninfo = "postgresql://{}:{}@{}:5432/{}".format(
                project_ctx.env["pg_user"],
                project_ctx.env["pg_password"],
                project_ctx.env["project_docker_host"],
                project_ctx.env["pg_dbname"]
            ),
            min_size=2,
            max_size=10,
            open=False
        )
        # Freeze on open, cant fix it
        await new_pool.open(wait=True)
        project_ctx.pgdb_pool = new_pool
        _dbpg_init_lock = False
        print("OK: dbpg_init, pool open")

async def dbpg_close():
    global _dbpg_init_lock
    if not _dbpg_init_lock and project_ctx.pgdb_pool:
        _dbpg_init_lock = True
        await project_ctx.pgdb_pool.close()
        project_ctx.pgdb_pool = None
        _dbpg_init_lock = False
        print("OK: dbpg_close, pool close")
