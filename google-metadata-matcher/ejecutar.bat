@echo off
rem -------------------------------
rem Asume que este run.bat está en la raíz de “mi‑project”
rem -------------------------------

rem 1) Sitúate en la carpeta del .bat
cd /d %~dp0

rem 2) Asegúrate de que existen las carpetas
if not exist "CarpetaEntrada"  echo "No existe carpeta de entrada" pause
if not exist "CarpetaSalida"  mkdir "CarpetaSalida"

rem 3) Lanza el script indicándole la ruta “src/merge_metadata.py”
python "%~dp0src\merge_metadata.py" "%~dp0CarpetaEntrada" "%~dp0CarpetaSalida"

rem 4) Pausa para que veas el resultado
pause
