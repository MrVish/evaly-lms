@echo off
REM Learning Management System Setup Script for Windows

echo Setting up Learning Management System...

REM Create data directory if it doesn't exist
if not exist data mkdir data

REM Copy environment file if it doesn't exist
if not exist backend\.env (
    copy backend\.env.example backend\.env
    echo Created backend/.env from example
)

REM Install root dependencies
echo Installing root dependencies...
npm install

REM Install frontend dependencies
echo Installing frontend dependencies...
cd frontend
npm install
cd ..

REM Install backend dependencies
echo Installing backend dependencies...
cd backend
pip install -r requirements.txt
cd ..

echo Setup complete!
echo.
echo To start the development environment:
echo   docker-compose up --build
echo.
echo Or run services individually:
echo   Backend: cd backend ^&^& uvicorn app.main:app --reload
echo   Frontend: cd frontend ^&^& npm run dev