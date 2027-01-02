# Installs Marrow @VERSION@ for the current user, on Windows:
#
#     irm @BASE@/install.ps1 | iex
#
# It puts one program into %LOCALAPPDATA%\Programs\Marrow and then runs `marrow setup`, which asks
# before anything is recorded. With $env:MARROW_NO_SETUP = 1 it stops after the first part.
# Marrow comes in two sizes. $env:MARROW_SIZE = 'full' adds the window and the icons in the taskbar,
# 'minimal' leaves them out and removes them if they are there. Without it an update keeps the size,
# and a first installation asks.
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
    $tray = Join-Path $dir 'marrow-tray.exe'
    $parts = Join-Path $dir 'desktop.new'
    $menu = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Marrow.lnk'
    $size = $env:MARROW_SIZE
    if ($size -and $size -notin 'minimal', 'full') { throw "marrow: MARROW_SIZE is '$size', but there are only minimal and full. Nothing was installed" }
    # A program that runs cannot be replaced, but it can be renamed.
    $replace = {
        param($from, $name)
        $at = Join-Path $dir "$name.exe"
        $old = Join-Path $dir "$name.old.exe"
        if (Test-Path $old) { Remove-Item $old -ErrorAction SilentlyContinue }
        if (Test-Path $at) { Move-Item $at $old -Force }
        Move-Item $from $at
        Remove-Item $old -ErrorAction SilentlyContinue
    }
    $me = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    # With "Run as administrator" the icons would get those rights, too, and pass them on to the window.
    # The built-in administrator has no others.
    $high = $me -notlike '*-500' -and ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    # These have no console, so PowerShell would not wait. With -Wait it would wait for the icons, too.
    $run = { param($words) $p = Start-Process $tray $words -PassThru; $null = $p.Handle; $p.WaitForExit(); $p.ExitCode -eq 0 }

    $cpu = if ($env:PROCESSOR_ARCHITEW6432) { $env:PROCESSOR_ARCHITEW6432 } else { $env:PROCESSOR_ARCHITECTURE }
    if ($cpu -ne 'AMD64') { throw "marrow: there is no program for Windows on $cpu, only for x86-64" }

    # With somebody else's administrator account everything would end up there, and Windows would never
    # start the recorder. The desktop of this session tells who is at the screen.
    $session = (Get-Process -Id $PID).SessionId
    $screen = Get-CimInstance Win32_Process -Filter "Name='explorer.exe' AND SessionId=$session" -ErrorAction SilentlyContinue |
        ForEach-Object { (Invoke-CimMethod $_ -MethodName GetOwnerSid -ErrorAction SilentlyContinue).Sid } | Where-Object { $_ }
    if ($screen -and $screen -notcontains $me) {
        throw "marrow: this window belongs to the account $env:USERNAME, but somebody else is signed in at the screen. Open PowerShell without 'Run as administrator' and run the same line there. Nothing was installed"
    }

    New-Item -ItemType Directory -Force $dir | Out-Null
    try {
        Invoke-WebRequest $url -OutFile $new -UseBasicParsing
        if ((Get-FileHash $new -Algorithm SHA256).Hash -ne $sha) { throw 'marrow: the download is damaged or was changed, nothing was installed' }
        $version = & $new --version
        if ($LASTEXITCODE -ne 0) { throw 'marrow: the program does not run here' }
        & $replace $new 'marrow'
    } finally {
        if (Test-Path $new) { Remove-Item $new }
    }
    Write-Host "Installed $version as $to"

    $asks = -not $env:MARROW_NO_SETUP -and -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected
    # An update brings along what is there, and icons that are already on start again.
    $on = Test-Path (Join-Path $env:APPDATA 'marrow\taskbar')
    $want = if ($size) { $size -eq 'full' } else { Test-Path $tray }
    if (-not $want -and -not $size -and $asks) {
        Write-Host "`nMarrow comes in two sizes. You can change this later."
        Write-Host '  Minimal  records in the background and shows everything in the terminal'
        Write-Host '  Full     also a window with the history, and small icons in the taskbar that show the load'
        $want = $on = (Read-Host 'Minimal or Full? [M/f]') -match '^f'
    }
    if ($size -eq 'minimal') {
        # Files of a program that just ended can stay locked for a moment.
        $remove = {
            param($path)
            foreach ($i in 1..30) {
                if (-not (Test-Path $path)) { return $true }
                Remove-Item $path -Force -ErrorAction SilentlyContinue
                if (Test-Path $path) { Start-Sleep -Milliseconds 500 }
            }
            -not (Test-Path $path)
        }
        $window = Join-Path $dir 'marrow-window.exe'
        $found = (Test-Path $tray) -or (Test-Path $window)
        if (-not (& $remove $window)) { throw 'marrow: the window of Marrow is open. Close it and run the same line again. The window and the icons were not removed' }
        # What `marrow-tray --off` does. That program is not started here, because this window may have
        # the rights of an administrator, and any program of this user could have replaced it. The
        # icons end by themselves within seconds when this file is gone.
        $mark = Join-Path $env:APPDATA 'marrow\taskbar'
        if (-not (& $remove $mark)) { throw 'marrow: the icons in the taskbar could not be switched off, so they were not removed' }
        $start = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Software\Microsoft\Windows\CurrentVersion\Run', $true)
        if ($start) {
            if ([string]$start.GetValue('Marrow') -like '*\marrow-tray.exe"') { $start.DeleteValue('Marrow') }
            $start.Close()
        }
        foreach ($path in $tray, (Join-Path $dir 'marrow-tray.old.exe'), (Join-Path $dir 'marrow-window.old.exe')) {
            if (-not (& $remove $path)) { throw "marrow: $path could not be removed" }
        }
        if ((Test-Path $menu) -and (New-Object -ComObject WScript.Shell).CreateShortcut($menu).TargetPath -like '*\marrow-window.exe') { Remove-Item $menu }
        if ($found) { Write-Host 'Removed the window and the icons. This is Marrow Minimal now, the history and the settings stay' }
    }
    if ($want) {
        try {
            if (Test-Path $parts) { Remove-Item $parts -Recurse }
            New-Item -ItemType Directory $parts | Out-Null
            $zip = Join-Path $parts 'archive.zip'
            Invoke-WebRequest '@BASE@/marrow-desktop-windows-x64.zip' -OutFile $zip -UseBasicParsing
            if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne '@SHA_DESKTOP_WINDOWS@') { throw 'marrow: the download is damaged or was changed, the window and the icons were not installed' }
            # Expand-Archive would draw its progress over the lines below.
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            [IO.Compression.ZipFile]::ExtractToDirectory($zip, $parts)
            foreach ($name in 'marrow-tray', 'marrow-window') { & $replace (Join-Path $parts "$name.exe") $name }
        } finally {
            if (Test-Path $parts) { Remove-Item $parts -Recurse }
        }
        $link = (New-Object -ComObject WScript.Shell).CreateShortcut($menu)
        $link.TargetPath = Join-Path $dir 'marrow-window.exe'
        $link.Description = 'System monitor that remembers'
        New-Item -ItemType Directory -Force (Split-Path $link.FullName) | Out-Null
        $link.Save()
        Write-Host 'Installed the window, it is in the start menu as Marrow'
        if (-not $on) { Write-Host "The icons in the taskbar are off. To switch them on, run`n  & '$tray' --on" }
        elseif ($high) {
            if (& $run '--on', '--later') { Write-Host 'The icons appear in the taskbar at your next sign-in, because this window runs as administrator' }
            else { Write-Host 'The icons could not be switched on' }
        } elseif (& $run '--on') { Write-Host 'The icons are in the taskbar, at first maybe behind its arrow. Their menu leads to the settings' }
        else { Write-Host 'The icons could not be started' }
    }

    # The Path of this user, read and written as it is, because it may contain names such as %USERPROFILE%.
    $key = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey('Environment')
    $path = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
    if (($path -split ';') -notcontains $dir) {
        $key.SetValue('Path', (@($path.TrimEnd(';'), $dir) | Where-Object { $_ }) -join ';', 'ExpandString')
        # Setting any variable this way tells the other programs. This one does not exist.
        [Environment]::SetEnvironmentVariable('MARROW_NOTHING', $null, 'User')
        Write-Host 'Added that directory to your Path, so marrow works in every new window'
    }
    $key.Close()
    if (($env:Path -split ';') -notcontains $dir) { $env:Path += ";$dir" }
    if ($asks) {
        Write-Host ''
        & $to setup
    } else {
        Write-Host "`nNo recorder was started. To choose when to record, or to restart a recorder after an update, run`n  & '$to' setup"
    }
}
Install-Marrow
