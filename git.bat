@echo off

set GIT="C:\core\.bin\git\bin\git.exe"

%GIT% add .
%GIT% commit -m "🚀 Update!"
%GIT% push origin master
