@echo off
rem Instala Anden, corre las pruebas, compila y abre la app.
rem Solo trabaja dentro de esta carpeta. El resultado queda en instalacion.log
setlocal
rem No ejecuta programas sueltos que alguien deje en esta carpeta.
set "NoDefaultCurrentDirectoryInExePath=1"
cd /d "%~dp0"
title Anden
set "LOG=instalacion.log"
echo Anden, instalacion del %DATE% %TIME%> "%LOG%"

where node >nul 2>nul
if errorlevel 1 goto sinnode
echo Node:>> "%LOG%"
call node -v >> "%LOG%" 2>&1
echo npm:>> "%LOG%"
call npm -v >> "%LOG%" 2>&1

echo.
echo  1 de 4. Instalando React y Vite. Puede tardar unos minutos...
echo ==== INSTALAR>> "%LOG%"
rem npm ci respeta package-lock.json: siempre las mismas versiones, con su huella comprobada.
call npm ci --no-fund --prefer-offline >> "%LOG%" 2>&1
if errorlevel 1 goto falla

echo  2 de 4. Corriendo las pruebas...
echo ==== PRUEBAS>> "%LOG%"
call npm test >> "%LOG%" 2>&1
if errorlevel 1 goto falla

echo  3 de 4. Compilando...
echo ==== COMPILAR>> "%LOG%"
call npm run build >> "%LOG%" 2>&1
if errorlevel 1 goto falla

echo ==== TODO BIEN>> "%LOG%"
echo  4 de 4. Todo bien. Abriendo la app en tu navegador.
echo.
echo  Deja esta ventana abierta mientras uses la app. Para cerrarla: Ctrl + C.
echo.
call npm run dev -- --open
goto fin

:sinnode
echo SIN NODE>> "%LOG%"
echo  No se encontro Node.js. Instalalo desde https://nodejs.org y vuelve a abrir este archivo.
goto fin

:falla
echo ==== FALLA>> "%LOG%"
echo.
echo  Algo fallo. El detalle quedo en instalacion.log, en esta misma carpeta.
echo  Si tienes otra ventana de Anden abierta, cierrala y vuelve a intentarlo.

:fin
echo.
pause
