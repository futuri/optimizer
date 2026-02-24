
### Instalar pipusandoget-pip.py

> Invoke-WebRequest -OutFile "C:\core\.bin\Python\get-pip.py" "https://bootstrap.pypa.io/get-pip.py"
> C:\core\.bin\Python\python.exe "C:\core\.bin\Python\get-pip.py"

> descomentar: python311._pth el import

### Crear entorno virtual
> C:\core\.bin\Python\Scripts\pip.exe
> C:\core\.bin\Python\python.exe -m pip install virtualenv
> C:\core\.bin\Python\python.exe -m virtualenv .venv
> .\.venv\Scripts\activate


### Para desarrollo habilitar el puerto 7000
New-NetFirewallRule -DisplayName "Django 7000" -Direction Inbound -Protocol TCP -LocalPort 7000 -Action Allow


### Dependencias
- Alternativa a redis: https://github.com/tporadowski/redis

# para odbc
https://www.microsoft.com/en-us/download/details.aspx?id=54920


### PIP
C:\core\.venv\Scripts\pip.exe install -r .\requirements.txt
C:\core\.venv\Scripts\pip.exe install --upgrade pip setuptools wheel
C:\core\.venv\Scripts\pip.exe install "twisted[tls,http2]" h2 priority

#otra forma
C:\core\.bin\Python\python.exe -m pip install psutil

### Celery
- celery ya no es compatible con windows, alternativas:
- celery -A core worker --loglevel=info --pool=threads --concurrency=4
- celery --app=app.app worker --pool=gevent --concurrency=8
- celery --app=app.app worker --pool=solo

#### Ejecucion 
> C:\core\.venv\Scripts\python.exe .\manage.py runserver 0.0.0.0:7000
> C:\core\.venv\Scripts\python.exe -m celery -A core worker --loglevel=info --pool=threads --concurrency=1

- Ejecutar baropt
> celery -A core worker --loglevel=info --pool=threads --concurrency=4 --queues=default
- Ejecutar monitor para cerrar alerts

cd C:\core
C:\core\.venv\Scripts\python.exe ./manage.py runserver 0.0.0.0:7000
C:\core\.venv\Scripts\python.exe ./commands/dialog.py
C:\core\.venv\Scripts\python.exe celery -A core worker --loglevel=info --pool=threads --concurrency=4 --queues=default


#reiniciar
shutdown /r /t 0


### USO DE GIT
C:\core\.bin\git\bin\git.exe pull origin master

### OBtener productos
C:\core\.venv\Scripts\python.exe .\manage.py productos

### Copiar mdb de backup
copy /Y "C:\core\.bin\HaiXun\Backup\Batch.mdb" "C:\core\.bin\HaiXun\"
copy /Y "C:\core\.bin\HaiXun\Backup\BarOpt.mdb" "C:\core\.bin\HaiXun" 


###USB
usbipd list
usbipd bind --busid 1-6
usbipd unbind --busid 1-6

C:\core\.venv\Scripts\python.exe manage.py collectstatic --noinput


C:\core\.bin\git\bin\git.exe checkout 320cac242dcdbdc3adc0a0b94e52d9d4b3e99da7


tasklist | findstr BarOpt
taskkill /F /PID XXXX


# eliminar proceso
C:\core>tasklist /v | findstr /i "BarOpt.exe"
BarOpt.exe                   41024 Console                    1   155,752 KB Unknown   DESKTOP-BJS8778\SAVEC                                   0:00:15 N/D
BarOpt.exe                   42152 Console                    1   151,348 KB Unknown         DESKTOP-BJS8778\SAVEC                                   0:00:17 N/D


C:\core>taskkill /PID 42152 /F