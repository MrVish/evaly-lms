@echo off
REM Database backup script for LMS (Windows)
REM Usage: backup-database.bat [backup-name]

setlocal enabledelayedexpansion

REM Configuration
if "%BACKUP_DIR%"=="" set BACKUP_DIR=.\backups
if "%DATABASE_PATH%"=="" set DATABASE_PATH=.\data\lms.db
if "%RETENTION_DAYS%"=="" set RETENTION_DAYS=30

REM Create backup directory if it doesn't exist
if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

REM Generate backup filename
if "%1"=="" (
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do set mydate=%%c%%a%%b
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do set mytime=%%a%%b
    set mytime=!mytime: =0!
    set BACKUP_NAME=lms-backup-!mydate!-!mytime!
) else (
    set BACKUP_NAME=%1
)

set BACKUP_FILE=%BACKUP_DIR%\%BACKUP_NAME%.db

echo Starting database backup...
echo Source: %DATABASE_PATH%
echo Destination: %BACKUP_FILE%

REM Check if source database exists
if not exist "%DATABASE_PATH%" (
    echo Error: Database file not found at %DATABASE_PATH%
    exit /b 1
)

REM Create backup using SQLite backup command
sqlite3 "%DATABASE_PATH%" ".backup '%BACKUP_FILE%'"

REM Verify backup
if exist "%BACKUP_FILE%" (
    for %%A in ("%BACKUP_FILE%") do set BACKUP_SIZE=%%~zA
    echo Backup completed successfully: %BACKUP_FILE% (!BACKUP_SIZE! bytes)
    
    REM Test backup integrity
    sqlite3 "%BACKUP_FILE%" "PRAGMA integrity_check;" >nul
    if !errorlevel! equ 0 (
        echo Backup integrity verified
    ) else (
        echo Warning: Backup integrity check failed
    )
) else (
    echo Error: Backup failed
    exit /b 1
)

REM Cleanup old backups (simplified - removes files older than specified days)
echo Cleaning up old backups...
forfiles /p "%BACKUP_DIR%" /m lms-backup-*.db /d -%RETENTION_DAYS% /c "cmd /c del @path" 2>nul

echo Backup process completed