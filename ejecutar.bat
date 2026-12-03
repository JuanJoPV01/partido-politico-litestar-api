@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
echo.
echo API local:    http://127.0.0.1:8000
echo Swagger:      http://127.0.0.1:8000/schema/swagger
echo Cliente web:  http://127.0.0.1:8000
echo.
uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
