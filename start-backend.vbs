Option Explicit
Dim ws
Set ws = CreateObject("WScript.Shell")
ws.CurrentDirectory = "D:\projects\ai-lianxishi\backend"
ws.Run """C:\Program Files\Java\jdk-17\bin\java.exe"" -jar ""D:\projects\ai-lianxishi\backend\target\ai-lianxishi-0.0.1-SNAPSHOT.jar""", 0, False
