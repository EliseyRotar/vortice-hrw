# Start fresh mesh node for live test
$log = "<PROJECT_DIR>\captures\mesh-node-live-2026-09-10"
New-Item -ItemType Directory -Path $log -Force | Out-Null
$logFile = Join-Path $log "run.log"
$outFile = "$logFile.out"
$errFile = "$logFile.err"
$script = "Set-Location '<PROJECT_DIR>\scripts'; python vortice_mesh_node.py --node-id 0x12345678 --log '$log' --duration 600"

$proc = Start-Process -FilePath "powershell" -ArgumentList "-NoProfile", "-Command", $script -WindowStyle Hidden -PassThru -RedirectStandardOutput $outFile -RedirectStandardError $errFile
Write-Host "Started PID $($proc.Id)"

Start-Sleep -Seconds 5

Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.StartTime -gt (Get-Date).AddMinutes(-1) } | Select-Object Id, StartTime | Format-Table | Out-String
Get-Content $outFile -ErrorAction SilentlyContinue | Select-Object -First 40
