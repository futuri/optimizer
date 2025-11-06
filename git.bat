@echo off
setlocal enabledelayedexpansion

set GIT="C:\core\.bin\git\bin\git.exe"

setlocal enabledelayedexpansion
set "emojis=🚀 ✨ 🎉 🔥 💡 🐛 📝 ⚡ 🎯 🚢 🌟 💼 🎨 🔧 📦 🐝 🎪 🌈 💎 🎭 🎸 🍕 🚗 ✅ 🔔 💬 🎁 🏆 🌺 🎲 🧩 🎬 🌍 🚁 🎓 🎨"
for /f %%A in ('powershell -Command "Get-Random -Maximum 35"') do set "rand=%%A"
call set "emoji=!emojis:*! =!" & for /L %%i in (1,1,!rand!) do set "emoji=!emoji:* =!"

%GIT% add .
%GIT% commit -m "!emoji! Update"
%GIT% push origin master

pause
