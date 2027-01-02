# Installs Marrow the way a person at an ordinary Windows computer does. Only for throwaway machines:
# it makes accounts, allows remote desktop and signs one of the accounts in at a screen.
#
#     $env:CI = 'true'; probes\desk.ps1 MARROW.EXE [DESKTOP.ZIP]
#
# The machines of continuous integration run everything as the built-in administrator, for whom
# Windows makes exceptions. Here an ordinary account installs, with and without "Run as
# administrator", types the answers, signs out and in again. Somebody else's account has to fail.
#
# With the archive of packaging/desktop.py it looks at the size Full instead: the answer f in both
# kinds of windows, and which rights the icons get.
param($marrow, $desktop, $python = 'python', $shots = 'shots')
$ErrorActionPreference = 'Stop'
if ($env:CI -ne 'true') { throw 'this makes accounts on this machine, see the first lines' }
$lab = 'C:\marrow-desk'
$script:bad = 0

function check($what, $ok) {
    if ($ok) { "ok   $what" } else { $script:bad++; "BAD  $what" }
}
# Runs a part of desk-inside.ps1 in the session of the person and returns what it said.
function inside($part, $level) {
    $a = New-ScheduledTaskAction -Execute powershell.exe -Argument "-NoProfile -ExecutionPolicy Bypass -File $lab\desk-inside.ps1 $part"
    $p = New-ScheduledTaskPrincipal -UserId "$env:COMPUTERNAME\tester" -LogonType Interactive -RunLevel $level
    Register-ScheduledTask "desk $part" -Action $a -Principal $p | Out-Null
    Start-ScheduledTask "desk $part"
    said $part
}
function said($part) {
    for ($i = 0; $i -lt 120 -and -not (Test-Path "$lab\$part.done"); $i++) { Start-Sleep 1 }
    if (Test-Path "$lab\$part.txt") { Get-Content "$lab\$part.txt" -Raw -Encoding utf8 } else { 'nothing came back' }
}
function show($part, $text) { "`n######## $part"; ($text -split "`r?`n" | Where-Object { $_.Trim() } | ForEach-Object { "   | $_" }) }
function sign_in {
    Start-Process mstsc '/v:127.0.0.2 /w:1024 /h:700'
    for ($i = 0; $i -lt 60 -and -not (Get-CimInstance Win32_Process -Filter "Name='explorer.exe'" | Where-Object { (Invoke-CimMethod $_ -MethodName GetOwner).User -eq 'tester' }); $i++) { Start-Sleep 1 }
    Start-Sleep 5
}
function sign_out {
    logoff (Get-Process explorer -IncludeUserName | Where-Object { $_.UserName -like '*\tester' }).SessionId
    Start-Sleep 8
}

New-Item -ItemType Directory -Force "$lab\files" | Out-Null
icacls $lab /grant '*S-1-5-32-545:(OI)(CI)M' | Out-Null
Copy-Item "$PSScriptRoot\desk-inside.ps1", "$PSScriptRoot\desk-type.py" $lab
foreach ($n in 'marrow-linux-x64', 'marrow-macos-arm64', 'marrow-windows-x64.exe') { Copy-Item $marrow "$lab\files\$n" }
foreach ($n in 'linux-x64.tar.gz', 'macos-arm64.tar.gz', 'windows-x64.zip') { Set-Content "$lab\files\marrow-desktop-$n" 'not in this test' }
if ($desktop) { Copy-Item $desktop "$lab\files\marrow-desktop-windows-x64.zip" -Force }
& $python "$PSScriptRoot\..\packaging\release.py" "$lab\files" test http://127.0.0.1:8123
& $python -m venv "$lab\venv"
& "$lab\venv\Scripts\python.exe" -m pip -q install pywinpty==3.1.2
$server = Start-Process $python "-m http.server 8123 --bind 127.0.0.1 --directory $lab\files" -PassThru -WindowStyle Hidden

try { Set-MpPreference -DisableRealtimeMonitoring $false } catch { }
$word = 'Pr0be-' + [guid]::NewGuid().ToString().Substring(0, 12)
$secret = ConvertTo-SecureString $word -AsPlainText -Force
foreach ($n in 'tester', 'somebody') {
    New-LocalUser $n -Password $secret | Out-Null
    Add-LocalGroupMember -SID S-1-5-32-544 -Member $n
}
Set-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server' fDenyTSConnections 0
$client = 'HKCU:\Software\Microsoft\Terminal Server Client'
New-Item $client -Force | Out-Null
Set-ItemProperty $client AuthenticationLevelOverride 0
if ($desktop) { Set-ItemProperty 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run' MarrowDesk "cmd.exe /c type nul > $lab\signed-in" }
cmdkey /generic:TERMSRV/127.0.0.2 /user:tester /pass:$word | Out-Null
sign_in
"virus scanner: $((Get-MpComputerStatus).RealTimeProtectionEnabled)"

if ($desktop) {
    # Windows starts what belongs to the sign-in some time after it, and would take the icons along if they
    # are installed before that. This entry tells when it is done.
    for ($i = 0; $i -lt 90 -and -not (Test-Path "$lab\signed-in"); $i++) { Start-Sleep 1 }
    check 'Windows has started what belongs to the sign-in' (Test-Path "$lab\signed-in")
    Start-Sleep 5
    $t = inside fullhigh Highest
    show 'Run as administrator, and the answer f' $t
    check 'this window has more rights' ($t -match 'this window: elevated True')
    check 'the window is installed and the icons wait' ($t -match 'Installed the window' -and $t -match 'at your next sign-in' -and $t -match 'icons: none')
    sign_out
    Get-Process mstsc -ErrorAction SilentlyContinue | Stop-Process
    sign_in
    $t = inside fulllater Limited
    show 'after signing in again' $t
    check 'the icons run once, with ordinary rights' ($t -match 'icons: elevated False\s*$')
    $t = inside fullback Limited
    show 'back to Minimal' $t
    check 'nothing of the desktop is left' ($t -match 'Minimal now' -and $t -match 'icons: none' -and $t -match 'left: marrow\.exe\s*$')
    $t = inside fulllow Limited
    show 'an ordinary window, and the answer f' $t
    check 'this one has ordinary rights' ($t -match 'this window: elevated False')
    check 'the icons start at once, with ordinary rights' ($t -match 'icons are in the taskbar' -and $t -match 'icons: elevated False\s*$')
    $t = inside fullafter Limited
    show 'after that window closed' $t
    check 'the icons are still there, once' ($t -match 'icons: elevated False\s*$')
    $t = inside fullhighback Highest
    show 'back to Minimal as administrator, with a planted program' $t
    check 'it has more rights and does not start that program' ($t -match 'this window: elevated True' -and $t -match 'planted started: False')
    check 'nothing of the desktop is left again' ($t -match 'Minimal now' -and $t -match 'icons: none' -and $t -match 'at sign-in: False' -and $t -match 'left: marrow\.exe\s*$')
    New-Item -ItemType Directory -Force $shots | Out-Null
    Copy-Item "$lab\*.png" $shots
    Stop-Process $server
    if ($script:bad) { "$script:bad differences"; exit 1 }
    'an ordinary user can install Marrow with the window and the icons'
    exit 0
}

$t = inside high Highest
show 'Run as administrator, the same account' $t
check 'it really has more rights' ($t -match 'S-1-16-12288')
check 'the recorder runs' ($t -match 'Recorder +running' -and $t -match 'setup ended with 0')
check 'it can be removed' ($t -match 'removing ended with 0')

$t = inside low Limited
show 'an ordinary window with typed answers, over what the administrator left' $t
check 'it has ordinary rights' ($t -match 'S-1-16-8192')
check 'the answers start the recorder' ($t -match 'Marrow is recording')
check 'the command works in the same window' ($t -match 'here: marrow ')

$t = inside again Limited
show 'a new window' $t
check 'the command is found and the recorder runs' ($t -match 'Recorder +running')

sign_out
check 'the recorder ends at sign-out' (-not (Get-Process marrow -ErrorAction SilentlyContinue))
Get-Process mstsc -ErrorAction SilentlyContinue | Stop-Process
sign_in
$t = inside later Limited
show 'after signing in again' $t
check 'the recorder runs again and the history is there' ($t -match 'Recorder +running' -and $t -match 'snapshots')

$null = inside old Highest
$t = inside stuck Limited
show 'over a task that only an administrator may change' $t
check 'it says how to go on and the old recorder still runs' ($t -match 'undo that first' -and $t -match 'Recorder +running')
$t = inside over Highest
show 'set up again as administrator' $t
check 'the administrator replaces the old task' ($t -match 'over ended with 0' -and $t -match 'Recorder +running')
$t = inside change Limited
show 'changed in an ordinary window after that' $t
check 'the ordinary window may change it now' ($t -match 'change ended with 0' -and $t -match 'Recorder +running')
$t = inside broken Limited
show 'the Task Scheduler refuses the new task after the old one is gone' $t
check 'the old task is back and records' ($t -match 'refused: True' -and $t -match 'did not accept' -and $t -match 'Recorder +running')
check 'the next change works again' ($t -match 'afterwards ended with 0')
$t = inside free Highest
show 'undone as administrator' $t
check 'then it is gone' ($t -match 'Done\.' -and $t -match 'Recorder +not running')

$who = New-Object System.Management.Automation.PSCredential('.\somebody', $secret)
Start-Process powershell.exe "-NoProfile -ExecutionPolicy Bypass -File $lab\desk-inside.ps1 other" -Credential $who -LoadUserProfile -WorkingDirectory $lab
$t = said other
show 'the account of somebody else' $t
check 'the installer refuses and says why' ($t -match 'somebody else is signed in' -and $t -match 'installed: False')
check 'setup says why the recorder does not start' ($t -match 'belongs to another account')

Stop-Process $server
if ($script:bad) { "$script:bad differences"; exit 1 }
'an ordinary user can install Marrow'
