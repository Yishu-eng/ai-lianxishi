@echo off
title AI Chain Lab - Start Services

echo ============================================
echo   AI Chain Lab - Dev Environment Starter
echo ============================================
echo.

echo [1/3] Starting Redis on port 6379...
start "Redis-6379" /min "C:\Program Files\Redis\redis-server.exe" "C:\Program Files\Redis\redis.windows.conf"

echo [2/3] Starting MinIO on ports 9000 / 9001...
set MINIO_ROOT_USER=minioadmin
set MINIO_ROOT_PASSWORD=minioadmin
start "MinIO-9000" /min "D:\projects\tools\minio.exe" server "D:\projects\tools\minio-data" --address ":9000" --console-address ":9001"

echo [3/3] Starting MySQL 8 on port 3307...
start "MySQL8-3307" /min "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld.exe" --basedir="C:/Program Files/MySQL/MySQL Server 8.4" --datadir="D:/projects/tools/mysql8-data" --port=3307 --console

echo Waiting for services...
timeout /t 6 /nobreak >nul

echo.
echo ============================================
echo   Verify in a new terminal:
echo   Redis:  "C:\Program Files\Redis\redis-cli.exe" ping  ==^> PONG
echo   MinIO:  http://localhost:9001  (minioadmin / minioadmin)
echo   MySQL:  "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -h 127.0.0.1 -P 3307 -u root
echo ============================================
echo.
pause
