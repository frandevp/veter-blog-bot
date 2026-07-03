@echo off
echo Instalando dependencias...
python -m venv venv
call venv\Scripts\activate.bat
pip install -r requirements.txt
echo.
echo Listo. Edita config.toml con tus credenciales y ejecuta:
echo   venv\Scripts\python main.py
pause
