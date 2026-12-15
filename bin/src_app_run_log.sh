#!/bin/bash
source .env
touch logs/curl_app.log
> logs/curl_app.log
exec > >(tee -a logs/curl_app.log) 2>&1
URL=http://127.0.0.1:$app_port1
curlexec="curl -sS"
cookieFile="-b logs/1.cookie -c logs/1.cookie"
#
PS4=$'\n\n+ '
set -x
# pages
$curlexec $URL
# session
$curlexec -i $cookieFile $URL/write_session
$curlexec -i $cookieFile $URL/read_session
# redis
$curlexec $URL/write_redis
$curlexec $URL/read_redis
# db
$curlexec $URL/db_insert_passenger
$curlexec $URL/db_select_random_passenger
# post data
$curlexec "$URL/url_args_example/hello/world?p1=1&p2=3"
$curlexec -X POST \
    -d '{"name":"Ada","role":"developer"}' \
    $URL/post_data_example

$curlexec -X POST \
    -d 'hello=world&name=windows' \
    $URL/post_data_example
# redirect
$curlexec -i $URL/redirect_example
# 404
$curlexec -i $URL/404-page
#
exit