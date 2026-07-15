Set objShell = CreateObject("WScript.Shell")
' Set the working directory to the project folder
objShell.CurrentDirectory = "d:\PROJECTS\2026\Desktop_Companion"
' Run pythonw.exe (which runs silently without a console window)
objShell.Run "d:\PROJECTS\2026\Desktop_Companion\.venv\Scripts\pythonw.exe master_pet.py", 0, False
