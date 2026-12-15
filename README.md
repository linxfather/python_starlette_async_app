# Python Starlette Async App

![Python async](doc/python_async.png)

Links for used projects:
- [Uvicorn](https://github.com/Kludex/uvicorn)
- [Starlette](https://github.com/Kludex/starlette)

Features:
- Transparent architecture without decorators
- Asynchronous application via uvicorn
- RawRoute - Full control over routes
    - Optionally, you can write Middleware
- Examples
    - PGSQL,
    - Redis,
    - Session
    - POST String, JSON, Form
    - GET Params, Query
    - RawRoute
    - 404 page
    - Starlette lifespan

## Python ANY project installation

```shell
cd project_dir
#
whoami # please no root
python3 --version
pip --version
pip install uv
uv --version # this may not work
```
Add "uv" to "bashrc"
```shell
~/.local/bin/uv --version
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
uv --version # this should work
```

### Python project venv

```shell
cd project_dir
#
python3 -m venv .venv
source .venv/bin/activate
uv --version
uv init

# exit venv (not now)
deactivate
```

### UV (package manager)

```shell
# install deps
uv sync
# add deps
uv add NAME

# see file
nano pyproject.toml
# export packages to "requirements.txt"
uv export --format requirements-txt > requirements.txt
nano requirements.txt
```
## Docker
```shell
cd project_dir
#
docker compose up -d
docker ps
#
docker compose stop
# WARNING!!! dont run down - containers are removed
# docker compose down
```
See ports
```shell
netstat -nltp | grep 127.0.0.1
tcp        0      0 127.0.0.1:6379
tcp        0      0 127.0.0.1:631
tcp        0      0 127.0.0.1:5432
tcp        0      0 127.0.0.1:38419
```
## DB Init
```shell
cd project_dir
#
docker ps # check containers is up
bash bin/pgsql.sh dbdump_import dbdump/airline.sql
```
## RUN
```shell
cd project_dir
# check python venv
# source .venv/bin/activate
python3 -m src.app
# run curl test
bash bin/src_app_run_log.sh
# see log
```
## App in terminal

![app](doc/app.jpg)

## Logs
- [logs-curl_app.log](logs/curl_app.log)
```
+ curl -sS http://127.0.0.1:8000
<h1>Wellcome</h1>

+ curl -sS -i -b logs/1.cookie -c logs/1.cookie http://127.0.0.1:8000/write_session
HTTP/1.1 200 OK
date: Tue, 15 Dec 2026 05:11:46 GMT
server: uvicorn
content-length: 27
content-type: application/json
vary: Cookie
set-cookie: session=eyJ0aW1lIjogMTc5NzMxMTUwNi40NTk1MTMyfQ==.ayDMEg.r3SIek5bM6Vk6Mze9bxsT8JMMDc; path=/; Max-Age=3600; httponly; samesite=lax

{"time":1797311506.4595132}

+ curl -sS -i -b logs/1.cookie -c logs/1.cookie http://127.0.0.1:8000/read_session
HTTP/1.1 200 OK
date: Tue, 15 Dec 2026 05:11:46 GMT
server: uvicorn
content-length: 27
content-type: application/json
vary: Cookie

{"time":1797311506.4595132}

+ curl -sS http://127.0.0.1:8000/write_redis
OK

+ curl -sS http://127.0.0.1:8000/read_redis
{"hello":"world","time":1797311506.4792993}

+ curl -sS http://127.0.0.1:8000/db_insert_passenger
[8]

+ curl -sS http://127.0.0.1:8000/db_select_random_passenger
[5,"Kristen Zimmerman"]

+ curl -sS 'http://127.0.0.1:8000/url_args_example/hello/world?p1=1&p2=3'
{
  "url_args_example": "",
  "path_params": {
    "arg1": "hello",
    "arg2": "world"
  },
  "query_params": "p1=1&p2=3",
  "url_path": "/url_args_example/hello/world"
}

+ curl -sS -X POST -d '{"name":"Ada","role":"developer"}' http://127.0.0.1:8000/post_data_example
{
  "content_type": "application/x-www-form-urlencoded",
  "str_data": "{\"name\":\"Ada\",\"role\":\"developer\"}",
  "form_data": {
    "{\"name\":\"Ada\",\"role\":\"developer\"}": ""
  },
  "json_data": {
    "name": "Ada",
    "role": "developer"
  }
}

+ curl -sS -X POST -d 'hello=world&name=windows' http://127.0.0.1:8000/post_data_example
{
  "content_type": "application/x-www-form-urlencoded",
  "str_data": "hello=world&name=windows",
  "form_data": {
    "hello": "world",
    "name": "windows"
  },
  "json_data": null
}

+ curl -sS -i http://127.0.0.1:8000/redirect_example
HTTP/1.1 303 See Other
date: Tue, 15 Dec 2026 05:11:46 GMT
server: uvicorn
location: /
content-length: 0

+ curl -sS -i http://127.0.0.1:8000/404-page
HTTP/1.1 404 Not Found
date: Tue, 15 Dec 2026 05:11:46 GMT
server: uvicorn
content-length: 29
content-type: text/html; charset=utf-8

<h1>404 - Page not found</h1>
`
```
## Raw Response

- `http://localhost:8000/raw_image`

![raw_image](doc/raw_image.jpg)

## License
- [MIT](LICENSE.md)
