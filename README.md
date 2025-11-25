Webmail Sorter - GUI (Updated)
==============================

This project is a Windows-friendly Tkinter GUI that extracts email addresses from any file (text or binary)
and classifies them by likely association with cPanel, Plesk, Roundcube, Horde, or generic Webmail.

Included:
- main.py            : Tkinter GUI entrypoint
- extractor.py       : Extraction + detection logic (improved)
- build_windows.ps1  : PowerShell script to build a one-file Windows exe via PyInstaller
- README_BUILD_WINDOWS.md : Build instructions for Windows
- sample_note.txt    : Notes referencing the uploaded sample file path
- LICENSE            : MIT license for the prototype

Sample uploaded file from this session (for convenience in the GUI):
/mnt/data/Webmail Sorter.exe
