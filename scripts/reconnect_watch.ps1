$log = '<PROJECT_DIR>\captures\session18_blind\reconnect_watch.log'
while ($true) {
  try {
    $iface = "WiFi"
    $line = (netsh wlan show interfaces interface=$iface 2>&1 | Select-String 'State\s+:') | Select-Object -First 1
    $st = if ($line) { ($line.ToString() -replace '.*State\s+:\s+', '').Trim() } else { 'NO-STATE' }
    if ($st -eq 'connected') {
      "$(Get-Date -Format 'HH:mm:ss') UP" | Add-Content $log
      Start-Sleep -Seconds 20
    } elseif ($st -in @('associating','authenticating','connecting')) {
      # let the handshake finish - never interrupt it
      "$(Get-Date -Format 'HH:mm:ss') HANDSHAKE ($st)" | Add-Content $log
      Start-Sleep -Seconds 8
    } else {
      "$(Get-Date -Format 'HH:mm:ss') DOWN ($st) -> connect v2_pw_pad12" | Add-Content $log
      netsh wlan connect name=v2_pw_pad12 interface=$iface 2>&1 | Out-Null
      Start-Sleep -Seconds 30
    }
  } catch {
    "$(Get-Date -Format 'HH:mm:ss') ERR $($_.Exception.Message)" | Add-Content $log
    Start-Sleep -Seconds 15
  }
}
