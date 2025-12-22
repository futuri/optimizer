@echo off
cd /d C:\core

:: Levanta tu script extra
::start cmd /k "C:\core\.venv\Scripts\python.exe commands\dialog.py"

:: Levanta Celery worker
start cmd /k "C:\core\.venv\Scripts\python.exe -m celery -A core worker --loglevel=info --pool=threads --concurrency=4 --queues=default"

:: Levanta Daphne (reemplaza runserver)
::start cmd /k "C:\core\.venv\Scripts\python.exe -m daphne -b 0.0.0.0 -p 7000 core.asgi:application --http-timeout 120"

::start cmd /k "C:\core\.venv\Scripts\python.exe .\manage.py runserver 0.0.0.0:7000
