# Installs Marrow @VERSION@ for the current user, on Windows:
#
#     irm @BASE@/install.ps1 | iex
#
# It puts one program into %LOCALAPPDATA%\Programs\Marrow and then runs `marrow setup`, which asks
# before anything is recorded. With $env:MARROW_NO_SETUP = 1 it stops after the first part.
# Everything is inside of a function, so a download that breaks off does nothing, and no `exit`
# closes the window of the person who runs this.
function Install-Marrow {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue' # drawing it makes downloads slow
    $url = '@BASE@/marrow-windows-x64.exe'
    $sha = '@SHA_WINDOWS@'
    $dir = Join-Path $env:LOCALAPPDATA 'Programs\Marrow'
    $to = Join-Path $dir 'marrow.exe'
    $new = Join-Path $dir 'marrow.new.exe'
    $old = Join-Path $dir 'marrow.old.exe'

    $cpu = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    if ($cpu -ne 'AMD64') { throw "marrow: there is no program for Windows on $cpu, only for x86-64" }

    New-Item -ItemType Directory -Force $dir | Out-Null
    try {
        Invoke-WebRequest $url -OutFile $new -UseBasicParsing
        if ((Get-FileHash $new -Algorithm SHA256).Hash -ne $sha) { throw 'marrow: the download is damaged or was changed, nothing was installed' }
        $version = & $new --version
        if ($LASTEXITCODE -ne 0) { throw 'marrow: the program does not run here' }
        # A program that runs cannot be replaced, but it can be renamed.
        if (Test-Path $old) { Remove-Item $old -ErrorAction SilentlyContinue }
        if (Test-Path $to) { Move-Item $to $old -Force }
        Move-Item $new $to
    } finally {
        if (Test-Path $new) { Remove-Item $new }
    }
    Remove-Item $old -ErrorAction SilentlyContinue
    Write-Host "Installed $version as $to"

    if (($env:Path -split ';') -notcontains $dir) {
        Write-Host "`nWindows does not look into $dir yet. To change that for new windows, run"
        Write-Host "  [Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path', 'User') + ';$dir', 'User')"
    }
    if (-not $env:MARROW_NO_SETUP -and -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected) {
        Write-Host ''
        & $to setup
    } else {
        Write-Host "`nNothing was started. To choose when to record, or to restart a recorder after an update, run`n  & '$to' setup"
    }
}
Install-Marrow
