# Requiere ejecutarse como administrador
Write-Host "Redirigiendo IP 47.91.163.68 a localhost..."
route -p add 47.91.163.68 mask 255.255.255.255 127.0.0.1
Write-Host "Ruta estática agregada. Puedes verificar con 'route print'"