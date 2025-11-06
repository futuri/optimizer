@echo off
setlocal enabledelayedexpansion

set GIT="C:\core\.bin\git\bin\git.exe"

%GIT% pull origin master

shutdown /r /t 0
