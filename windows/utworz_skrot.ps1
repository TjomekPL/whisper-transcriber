$Dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $Dir "venv\Scripts\pythonw.exe"
$Script = Join-Path $Dir "transkrypcja_whisper.py"
$Desktop = [Environment]::GetFolderPath("Desktop")
$ShortcutPath = Join-Path $Desktop "Transkrypcja Whisper.lnk"

if (-Not (Test-Path $PythonExe)) {
    Write-Host "Nie znaleziono venv\Scripts\pythonw.exe"
    Write-Host "Najpierw uruchom zainstaluj_zaleznosci.bat"
    Read-Host "Nacisnij Enter, aby zamknac"
    exit 1
}

$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $PythonExe
$Shortcut.Arguments = "`"$Script`""
$Shortcut.WorkingDirectory = $Dir
$Shortcut.IconLocation = $PythonExe
$Shortcut.Save()

Write-Host "Skrot utworzony na pulpicie: $ShortcutPath"
Read-Host "Nacisnij Enter, aby zamknac"
