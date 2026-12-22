$log = '<PROJECT_DIR>\captures\session18_blind\ip_fix.log'
function W($m) { "$(Get-Date -Format 'HH:mm:ss') $m" | Out-File -FilePath $log -Append -Encoding utf8 }
W "=== ip fix start (elevated) ==="
try { New-NetIPAddress -InterfaceAlias WiFi -IPAddress 10.77.99.100 -PrefixLength 24 -ErrorAction Stop | Out-Null; W "static IP set" } catch {
  try {
    netsh interface ipv4 set address name=WiFi source=static address=10.77.99.100 mask=255.255.255.0 | Out-Null
    W "static IP set via netsh"
  } catch { W "FAILED: $($_.Exception.Message)" }
}
try { Set-NetAdapterPowerManagement -Name WiFi -AllowComputerToTurnOffDevice Disabled -ErrorAction Stop; W "power mgmt disabled" } catch { W "power mgmt: $($_.Exception.Message)" }
Start-Sleep -Seconds 3
W "--- verify ---"
Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias WiFi -ErrorAction SilentlyContinue | Out-File -FilePath $log -Append -Encoding utf8
ping -n 5 10.77.99.1 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
$t = New-Object System.Net.Sockets.TcpClient
$r = $t.BeginConnect('10.77.99.1', 5555, $null, $null)
if ($r.AsyncWaitHandle.WaitOne(6000, $false) -and $t.Connected) { W "TCP 5555 OK" ; $t.Close() } else { W "TCP 5555 FAIL" }
W "=== ip fix end ==="
