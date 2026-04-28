#!/bin/sh

python manage.py tickle &
exec gunicorn config.wsgi:application --bind 0.0.0.0:8080
