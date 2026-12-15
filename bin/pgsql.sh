#!/bin/bash

# bash bin/pgsql.sh dbdump_import dbdump/airline.sql

# FOR debian (ubuntu, mint)
## apt update && apt install postgresql-client

source .env

if [ "$1" = 'dbdump_import' ] && [ -f "$2" ]; then
    PGPASSWORD=$pg_password psql -h $project_docker_host -p 5432 -U $pg_user -f $2
    echo OK $2 imported
fi
