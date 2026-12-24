@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo "No .venv found. Run setup first."
  pause
  exit /b 1
)

echo ==========================================
echo   Expense Tracker - Starting Services
echo ==========================================

start "Expense Tracker API" .venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000 --workers 1
timeout /t 3 >nul
start "Expense Tracker UI" .venv\Scripts\python.exe -m streamlit run frontend/app.py --server.port 8501 --browser.gatherUsageStats false

echo ==========================================
echo   Servers started!
echo   - API:    http://localhost:8000
echo   - UI:     http://localhost:8501
echo   - Docs:   http://localhost:8000/docs
echo ==========================================

timeout /t 5
start http://localhost:8501
