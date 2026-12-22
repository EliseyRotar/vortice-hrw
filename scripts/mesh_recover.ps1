$log = '<PROJECT_DIR>\captures\session18_blind\mesh_recover.log'
function W($m) { $m | Out-File -FilePath $log -Append -Encoding utf8 }
W "=== mesh recover start $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ==="
try {
  Disable-NetAdapter -Name 'WiFi' -Confirm:$false -ErrorAction Stop
  W "adapter disabled"
} catch { W "disable failed: $($_.Exception.Message)" }
Start-Sleep -Seconds 4
try {
  Enable-NetAdapter -Name 'WiFi' -Confirm:$false -ErrorAction Stop
  W "adapter enabled"
} catch { W "enable failed: $($_.Exception.Message)" }
Start-Sleep -Seconds 12
netsh wlan show radio 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
W "--- connect attempt ---"
netsh wlan connect name=v2_pw_pad12 interface=WiFi 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
Start-Sleep -Seconds 15
netsh wlan show interfaces 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
W "--- ip ---"
Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias WiFi -ErrorAction SilentlyContinue | Out-File -FilePath $log -Append -Encoding utf8
W "--- ping ---"
ping -n 4 10.77.99.1 2>&1 | Out-File -FilePath $log -Append -Encoding utf8
W "=== mesh recover end $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ==="
