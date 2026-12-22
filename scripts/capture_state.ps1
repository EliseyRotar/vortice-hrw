$ErrorActionPreference = 'Continue'
$tag = Get-Date -Format 'yyyyMMdd_HHmmss'
$outDir = '<PROJECT_DIR>\captures'
if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir -Force | Out-Null }
$out = Join-Path $outDir ("pre_connect_" + $tag + ".txt")
$sections = @()
$sections += "=== Pre-connect state captured at $tag ==="
$sections += ""
$sections += "=== netsh wlan show interfaces ==="
$sections += (netsh wlan show interfaces 2>&1 | Out-String)
$sections += ""
$sections += "=== ipconfig /all ==="
$sections += (ipconfig /all 2>&1 | Out-String)
$sections += ""
$sections += "=== arp -a ==="
$sections += (arp -a 2>&1 | Out-String)
$sections += ""
$sections += "=== route print ==="
$sections += (route print 2>&1 | Out-String)
$sections += ""
$sections += "=== Get-NetNeighbor (IPv6) ==="
$sections += (Get-NetNeighbor 2>&1 | Out-String)
$sections += ""
$sections += "=== Get-NetIPAddress ==="
$sections += (Get-NetIPAddress 2>&1 | Out-String)
$sections += ""
$sections += "=== Get-NetRoute ==="
$sections += (Get-NetRoute 2>&1 | Out-String)
$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($out, ($sections -join "`n"), $Utf8NoBom)
Write-Host "Saved: $out"
Get-Item $out | Format-List Name, Length