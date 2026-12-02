# Upload our program to a MechDog over USB and check that no byte was lost.
# Works without the Hiwonder editor (the editor sometimes drops bytes in big files).
#
# Run from the repository folder (VS Code terminal or Claude Code):
#   powershell -ExecutionPolicy Bypass -File 06_개발/control/deploy.ps1 -Port COM4
#   powershell -ExecutionPolicy Bypass -File 06_개발/control/deploy.ps1 -Port COM4 -Mode check
#   powershell -ExecutionPolicy Bypass -File 06_개발/control/deploy.ps1 -Port COM4 -Mode demo_on
#   powershell -ExecutionPolicy Bypass -File 06_개발/control/deploy.ps1 -Port COM4 -Mode demo_off
#
# Modes
#   upload   (default) upload the files below, then check them
#   check    only check: are the files on the MechDog the same as in this repository?
#   demo_on  main.py -> "import sit_dog": the demo starts when the power is turned on
#   demo_off main.py back to the original (main_backup.py): the phone app works again
#
# Close the Hiwonder editor first (only one program can use the COM port).

param(
    [string]$Port = "COM4",
    [ValidateSet("upload", "check", "demo_on", "demo_off")]
    [string]$Mode = "upload"
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dev = Split-Path -Parent $here
$Files = @(
    "$dev\sound\dog_faces.py",
    "$dev\sound\sound_face.py",
    "$dev\motion\dog_moves.py",
    "$dev\motion\motion.py",
    "$here\sit_dog.py",
    "$here\battery_log.py",
    "$dev\vision\accuracy_test.py"
)
$latin = [System.Text.Encoding]::GetEncoding(28591)

if ([System.IO.Ports.SerialPort]::GetPortNames() -notcontains $Port) {
    Write-Host "$Port not found. Plug in the USB cable firmly and turn the MechDog on."
    Write-Host ("Ports now: " + (([System.IO.Ports.SerialPort]::GetPortNames()) -join ", "))
    exit 1
}

function Invoke-Device([string]$code, [int]$timeoutMs = 15000) {
    # run MicroPython code through raw REPL and return what it printed
    $p = New-Object System.IO.Ports.SerialPort $Port, 115200, "None", 8, "One"
    $p.DtrEnable = $false; $p.RtsEnable = $false
    $p.Encoding = $latin
    $p.Open()
    try {
        function ReadFor($ms) {
            $sw = [Diagnostics.Stopwatch]::StartNew(); $s = ""
            while ($sw.ElapsedMilliseconds -lt $ms) { $s += $p.ReadExisting(); Start-Sleep -Milliseconds 30 }
            return $s
        }
        $r = ""
        for ($try = 0; $try -lt 4 -and $r -notmatch "raw REPL"; $try++) {
            $p.Write([string][char]13 + [char]3); Start-Sleep -Milliseconds 300
            $p.Write([string][char]3); $null = ReadFor 1500
            $p.Write([string][char]1); $r = ReadFor 1000
        }
        if ($r -notmatch "raw REPL") { throw "MechDog does not answer on $Port (is the editor open? is the power on?)" }
        $bytes = $latin.GetBytes(($code -replace "`r`n", "`n"))
        for ($i = 0; $i -lt $bytes.Length; $i += 64) {
            $p.Write($bytes, $i, [Math]::Min(64, $bytes.Length - $i)); Start-Sleep -Milliseconds 25
        }
        $p.Write([string][char]4)
        $out = ""; $sw = [Diagnostics.Stopwatch]::StartNew()
        while ($sw.ElapsedMilliseconds -lt $timeoutMs) {
            $out += $p.ReadExisting()
            if ($out -match "\x04[^\x04]*\x04>?$" -or $out -match "\x04>") { break }
            Start-Sleep -Milliseconds 50
        }
        $p.Write([string][char]2); $null = ReadFor 300
        return ($out -replace "[^\x09\x0a\x0d\x20-\x7e]", "")
    } finally { $p.Close() }
}

function Get-Bytes([string]$path) {
    # the repository may have CRLF line ends; the MechDog gets LF
    $b = [System.IO.File]::ReadAllBytes($path)
    $t = $latin.GetString($b) -replace "`r`n", "`n"
    foreach ($ch in $t.ToCharArray()) { if ([int]$ch -gt 127) { throw "$path has a non-English letter (MechDog SyntaxError)" } }
    return $latin.GetBytes($t)
}

function Get-Sha([byte[]]$b) {
    $h = [System.Security.Cryptography.SHA256]::Create().ComputeHash($b)
    return (($h | ForEach-Object { $_.ToString("x2") }) -join "")
}

function Test-Files {
    $bad = 0
    foreach ($f in $Files) {
        $name = Split-Path -Leaf $f
        $sha = Get-Sha (Get-Bytes $f)
        # read in 1 KB pieces: reading a 16 KB file at once ran out of memory and showed a false DIFF (12/2)
        $code = "import gc, hashlib, ubinascii`ngc.collect()`ntry:`n    f = open('$name', 'rb')`n    h = hashlib.sha256()`n    n = 0`n    while True:`n        c = f.read(1024)`n        if not c:`n            break`n        n += len(c)`n        h.update(c)`n    f.close()`n    print('R', n, ubinascii.hexlify(h.digest()).decode())`nexcept Exception as e:`n    print('R missing')`n"
        $out = Invoke-Device $code
        if ($out -match "R (\d+) ([0-9a-f]{64})" -and $Matches[2] -eq $sha) {
            Write-Host ("OK      {0} ({1} bytes)" -f $name, $Matches[1])
        } else {
            Write-Host ("DIFF    {0} -> old version, missing or broken: run upload" -f $name); $bad++
        }
    }
    return $bad
}

if ($Mode -eq "upload") {
    foreach ($f in $Files) {
        $name = Split-Path -Leaf $f
        $data = Get-Bytes $f
        Write-Host ("upload  {0} ({1} bytes)" -f $name, $data.Length)
        for ($i = 0; $i -lt $data.Length; $i += 1500) {
            $part = $data[$i..([Math]::Min($i + 1500, $data.Length) - 1)]
            $b64 = [Convert]::ToBase64String([byte[]]$part)
            # not $mode: PowerShell names ignore case, so it would be the same as $Mode above
            $writeMode = if ($i -eq 0) { "wb" } else { "ab" }
            $code = "import gc`ngc.collect()`nimport ubinascii`nf = open('$name', '$writeMode')`nf.write(ubinascii.a2b_base64('$b64'))`nf.close()`nprint('PART_OK')`n"
            $out = Invoke-Device $code
            if ($out -notmatch "PART_OK") { throw "upload failed at $name byte $i : $out (turn the MechDog off and on, then try again)" }
        }
    }
    Write-Host "--- check ---"
    $bad = Test-Files
    if ($bad -eq 0) { Write-Host "ALL OK: $($Files.Count) files" } else { Write-Host "$bad file(s) broken -> run upload again" }
}
elseif ($Mode -eq "check") {
    $bad = Test-Files
    if ($bad -eq 0) { Write-Host "ALL OK: $($Files.Count) files" } else { Write-Host "$bad file(s) different from this repository" }
}
elseif ($Mode -eq "demo_on") {
    $code = "import os`nif 'main_backup.py' not in os.listdir():`n    f = open('main.py'); old = f.read(); f.close()`n    f = open('main_backup.py', 'w'); f.write(old); f.close()`n    print('backup saved: main_backup.py', len(old))`nf = open('main.py', 'w'); f.write('import time\ntime.sleep(1)\nimport sit_dog\n'); f.close()`nprint('main.py -> import sit_dog')`n"
    Write-Host (Invoke-Device $code)
    Write-Host "Unplug USB, turn the power off and on -> beep -> demo starts"
}
elseif ($Mode -eq "demo_off") {
    $code = "import os`nif 'main_backup.py' in os.listdir():`n    f = open('main_backup.py'); old = f.read(); f.close()`n    f = open('main.py', 'w'); f.write(old); f.close()`n    print('main.py restored from main_backup.py', len(old))`nelse:`n    print('no main_backup.py: main.py not changed')`n"
    Write-Host (Invoke-Device $code)
}
