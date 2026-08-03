$Dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $Dir "venv\Scripts\pythonw.exe"
$Script = Join-Path $Dir "whisper_transcriber.py"
$IconPath = Join-Path $Dir "icon.ico"
$Desktop = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $Desktop "Whisper Transcriber.lnk"

if (-Not (Test-Path $PythonExe)) {
    Write-Host "Could not find venv\Scripts\pythonw.exe"
    Write-Host "Run install.bat first."
    Read-Host "Press Enter to close"
    exit 1
}

$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $PythonExe
$Shortcut.Arguments = "`"$Script`""
$Shortcut.WorkingDirectory = $Dir
if (Test-Path $IconPath) {
    $Shortcut.IconLocation = $IconPath
} else {
    $Shortcut.IconLocation = $PythonExe
}
$Shortcut.Save()

Write-Host "Shortcut created on the desktop: $ShortcutPath"
Read-Host "Press Enter to close"
