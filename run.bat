@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo "No .venv found. Run setup first."
  pause
  exit /b 1
)
start "Expense Tracker API" .venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
timeout /t 3 >nul
start "Expense Tracker UI" .venv\Scripts\python.exe -m streamlit run frontend/app.py --server.port 8501 --browser.gatherUsageStats false
