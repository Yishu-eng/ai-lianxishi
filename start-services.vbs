Option Explicit
Dim ws, env
Set ws = CreateObject("WScript.Shell")
Set env = ws.Environment("PROCESS")

env("MINIO_ROOT_USER") = "minioadmin"
env("MINIO_ROOT_PASSWORD") = "minioadmin"

ws.Run """C:\Program Files\Redis\redis-server.exe"" ""C:\Program Files\Redis\redis.windows.conf""", 0, False
ws.Run """D:\projects\tools\minio.exe"" server D:\projects\tools\minio-data --address :9000 --console-address :9001", 0, False
ws.Run """C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld.exe"" --basedir=""C:/Program Files/MySQL/MySQL Server 8.4"" --datadir=D:/projects/tools/mysql8-data --port=3307 --console", 0, False

WScript.Sleep 8000
MsgBox "Services started:" & vbCrLf & "Redis  : 6379" & vbCrLf & "MinIO  : 9000 / 9001" & vbCrLf & "MySQL8 : 3307", 64, "AI Chain Lab"
