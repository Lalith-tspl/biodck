@echo off
echo Starting Medical Dashboard Backend...
echo.
echo Backend will run on: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
cd src
uvicorn fastapi_ocr_processor:app --reload --host 0.0.0.0 --port 8000
