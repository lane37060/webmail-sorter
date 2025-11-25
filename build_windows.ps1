# PowerShell build script to package the Tkinter GUI into a one-file Windows executable using PyInstaller.
param([string]$python = "python", [string]$name = "WebmailSorterGUI")
& $python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install pyinstaller
pyinstaller --onefile --name $name --windowed main.py
