$log = '<PROJECT_DIR>\captures\session18_blind\wifi2_mesh.log'
function W($m) { "$(Get-Date -Format 'HH:mm:ss') $m" | Out-File -FilePath $log -Append -Encoding utf8 }
W "=== wifi2 mesh setup (elevated) ==="
try { Set-NetAdapterPowerManagement -Name 'WiFi 2' -AllowComputerToTurnOffDevice Disabled -ErrorAction Stop; W "power mgmt disabled" } catch { W "power mgmt: $($_.Exception.Message)" }
try { Enable-NetAdapter -Name 'WiFi 2' -Confirm:$false -ErrorAction Stop } catch { W "enable: $($_.Exception.Message)" }
try { New-NetIPAddress -InterfaceAlias 'WiFi 2' -IPAddress 10.77.99.101 -PrefixLength 24 -ErrorAction Stop | Out-Null; W "static IP set" } catch {
  try { netsh interface ipv4 set address name="WiFi 2" source=static address=10.77.99.101 mask=255.255.255.0 | Out-Null; W "static via netsh" } catch { W "IP FAIL $($_.Exception.Message)" }
}
Start-Sleep -Seconds 2
W "--- connect to mesh ---"
netsh wlan connect name=v2_pw_pad12 interface="WiFi 2" 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
Start-Sleep -Seconds 15
netsh wlan show interfaces interface="WiFi 2" 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
W "--- bound tests ---"
ping -n 4 -S 10.77.99.101 10.77.99.1 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
$t = New-Object System.Net.Sockets.TcpClient
try {
  $t.Bind((New-Object System.Net.IPEndPoint([System.Net.IPAddress]::Parse('10.77.99.101'), 0)))
  $r = $t.BeginConnect('10.77.99.1', 5555, $null, $null)
  if ($r.AsyncWaitHandle.WaitOne(7000, $false) -and $t.Connected) { W "TCP 5555 OK from .101" } else { W "TCP fail from .101" }
} catch { W "TCP err $($_.Exception.Message)" }
finally { $t.Close() }
W "=== done ==="
