Option Explicit
Dim ws, env, newPath
Set ws = CreateObject("WScript.Shell")
Set env = ws.Environment("PROCESS")
newPath = "C:\Program Files\Java\jdk-17\bin;" & env("PATH")
env("JAVA_HOME") = "C:\Program Files\Java\jdk-17"
env("PATH") = newPath
ws.Run "cmd.exe /k echo [Dev Terminal] JAVA_HOME=" & env("JAVA_HOME") & " && echo JDK17 is now first in PATH && echo.", 1, False
