# The part of desk.ps1 that runs as the person.
param($part)
$ErrorActionPreference = 'Continue'
$lab = 'C:\marrow-desk'
$line = 'irm http://127.0.0.1:8123/install.ps1 | iex'
$m = "$env:LOCALAPPDATA\Programs\Marrow\marrow.exe"
if ($part -like 'full*') {
    Add-Type -TypeDefinition @'
using System; using System.Diagnostics; using System.Runtime.InteropServices;
public class Rights {
    [DllImport("kernel32")] static extern IntPtr OpenProcess(uint want, bool inherit, int pid);
    [DllImport("advapi32")] static extern bool OpenProcessToken(IntPtr process, uint want, out IntPtr token);
    [DllImport("advapi32")] static extern bool GetTokenInformation(IntPtr token, int what, out int value, int size, out int got);
    // 0x1000 only asks for facts about a process, 8 for reading its rights, 20 is TokenElevation.
    public static string Of(int pid) {
        IntPtr token; int value, got;
        if (!OpenProcessToken(OpenProcess(0x1000, false, pid), 8, out token) || !GetTokenInformation(token, 20, out value, 4, out got)) return "unknown";
        return "elevated " + (value != 0);
    }
}
'@
}
function icons {
    $all = @(Get-Process marrow-tray -ErrorAction SilentlyContinue | ForEach-Object { [Rights]::Of($_.Id) })
    "icons: $(if ($all) { $all -join ', ' } else { 'none' })"
}
function picture($name) {
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $i = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    [System.Drawing.Graphics]::FromImage($i).CopyFromScreen(0, 0, 0, 0, $b.Size)
    $i.Save("$lab\$name.png")
}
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
        { $_ -in 'fullhigh', 'fulllow' } {
            "this window: $([Rights]::Of($PID))"
            & "$lab\venv\Scripts\python.exe" "$lab\desk-type.py" $line f
            Start-Sleep 3
            icons
        }
        { $_ -in 'fulllater', 'fullafter' } {
            # Windows holds back what starts at sign-in for some seconds.
            for ($i = 0; $i -lt 60 -and -not (Get-Process marrow-tray -ErrorAction SilentlyContinue); $i++) { Start-Sleep 1 }
            Start-Sleep 4
            picture $part
            icons
        }
        'fullback' {
            $env:MARROW_NO_SETUP = 1
            $env:MARROW_SIZE = 'minimal'
            Invoke-Expression $line 6>&1
            icons
            "left: $((Get-ChildItem (Split-Path $m)).Name -join ', ')"
        }
        'fullhighback' {
            # Somebody put another program in place of the icons, which still run under their old name.
            $at = Split-Path $m
            Move-Item "$at\marrow-tray.exe" "$at\marrow-tray.old.exe"
            Add-Type -OutputType ConsoleApplication -OutputAssembly "$at\marrow-tray.exe" -TypeDefinition 'class Other { static void Main() { System.IO.File.WriteAllText(@"C:\marrow-desk\planted", ""); } }'
            "this window: $([Rights]::Of($PID))"
            $env:MARROW_NO_SETUP = 1
            $env:MARROW_SIZE = 'minimal'
            Invoke-Expression $line 6>&1
            icons
            "planted started: $(Test-Path "$lab\planted")"
            "at sign-in: $([bool](Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run').Marrow)"
            "left: $((Get-ChildItem $at).Name -join ', ')"
        }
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
