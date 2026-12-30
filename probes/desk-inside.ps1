# The part of desk.ps1 that runs as the person.
param($part)
$ErrorActionPreference = 'Continue'
$lab = 'C:\marrow-desk'
$line = 'irm http://127.0.0.1:8123/install.ps1 | iex'
$m = "$env:LOCALAPPDATA\Programs\Marrow\marrow.exe"
& {
    whoami /groups | Select-String 'S-1-16-'
    switch ($part) {
        'high' {
            $env:MARROW_NO_SETUP = 1
            Invoke-Expression $line
            & $m setup --mode login --limit 64MB --yes
            "setup ended with $LASTEXITCODE"
            & $m doctor
            & $m setup --mode manual --yes
            "removing ended with $LASTEXITCODE"
        }
        'low' { & "$lab\venv\Scripts\python.exe" "$lab\desk-type.py" $line }
        'other' {
            try { Invoke-Expression $line } catch { "$_" }
            "installed: $(Test-Path $m)"
            Copy-Item "$lab\files\marrow-windows-x64.exe" "$env:LOCALAPPDATA\marrow.exe"
            # Its errors would be turned into records by this old PowerShell and broken into lines.
            cmd /c """$env:LOCALAPPDATA\marrow.exe"" setup --mode login --limit 64MB --yes 2>&1"
            & "$env:LOCALAPPDATA\marrow.exe" setup --mode manual --yes
        }
        default {
            if ($part -eq 'later') { Start-Sleep 5 }
            marrow doctor
        }
    }
} 2>&1 | Out-String -Width 400 | Set-Content "$lab\$part.txt" -Encoding utf8
New-Item "$lab\$part.done" | Out-Null
