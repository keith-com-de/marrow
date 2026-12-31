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
            # What is left here is what the ordinary window finds.
            & $m setup --mode login --limit 64MB --yes
        }
        'old' {
            # A task the way version 0.1.0-alpha.1 made it in such a window.
            $x = "$lab\old.xml"
            (Get-Content "$env:APPDATA\marrow\task.xml") -notmatch 'SecurityDescriptor' | Set-Content $x -Encoding unicode
            $name = "Marrow $env:USERDOMAIN $env:USERNAME"
            schtasks /End /TN $name
            Start-Sleep 4
            schtasks /Delete /TN $name /F
            schtasks /Create /TN $name /XML $x
        }
        'stuck' {
            cmd /c "marrow setup --limit 128MB --yes 2>&1"
            Start-Sleep 5
            marrow doctor
        }
        'over' { & $m setup --mode login --limit 96MB --yes; "over ended with $LASTEXITCODE"; & $m doctor }
        'change' { & $m setup --limit 80MB --yes; "change ended with $LASTEXITCODE"; & $m doctor }
        'broken' {
            # Programs that pass everything on, except that the first new task is refused.
            $root = "$lab\windows"
            New-Item -ItemType Directory -Force "$root\System32\WindowsPowerShell\v1.0" | Out-Null
            Add-Type -OutputType ConsoleApplication -OutputAssembly "$lab\pass.exe" -TypeDefinition @'
using System; using System.Diagnostics; using System.IO;
class Pass { static int Main(string[] a) {
    string own = Process.GetCurrentProcess().MainModule.FileName, flag = @"C:\marrow-desk\refused";
    if (own.EndsWith("schtasks.exe") && a[0] == "/Create" && !File.Exists(flag)) { File.WriteAllText(flag, ""); return 1; }
    Environment.SetEnvironmentVariable("SystemRoot", @"C:\Windows");
    for (int i = 0; i < a.Length; i++) a[i] = "\"" + a[i] + "\"";
    var p = Process.Start(new ProcessStartInfo(own.Replace(@"C:\marrow-desk\windows", @"C:\Windows"), string.Join(" ", a)) { UseShellExecute = false });
    p.WaitForExit(); return p.ExitCode;
} }
'@
            foreach ($n in 'schtasks', 'whoami', 'WindowsPowerShell\v1.0\powershell') { Copy-Item "$lab\pass.exe" "$root\System32\$n.exe" }
            $env:SystemRoot = $root
            cmd /c "marrow setup --limit 72MB --yes 2>&1"
            $env:SystemRoot = 'C:\Windows'
            "refused: $(Test-Path "$lab\refused")"
            Start-Sleep 5
            marrow doctor
            marrow setup --limit 76MB --yes
            "afterwards ended with $LASTEXITCODE"
        }
        'free' { & $m setup --mode manual --yes; & $m doctor }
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
