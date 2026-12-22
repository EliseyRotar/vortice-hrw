# Native Wi-Fi scanner using Windows.Devices.WiFi (no Location permission needed)
# Usage: powershell -ExecutionPolicy Bypass -File wifi_scan.ps1
import sys
import subprocess
import json

powershell_script = r'''
$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
Function Await($o) { $t = $asTaskGeneric.MakeGenericMethod($o.GetType()); return $t.Invoke($null, @($o)) }

$access = [Windows.Devices.WiFi.WiFiAdapter,Windows.Devices.WiFi,ContentType=WindowsRuntime]
$adapters = Await([Windows.Devices.WiFi.WiFiAdapter]::FindAllAdaptersAsync())

Write-Host ("Found {0} Wi-Fi adapter(s)" -f $adapters.Count)
$idx = 0
foreach ($adapter in $adapters) {
    $idx++
    Write-Host ""
    Write-Host "===== ADAPTER #$idx ====="
    Write-Host ("NetworkAdapter      : " + $adapter.NetworkAdapter.NetworkAdapterId)
    Write-Host ("Interface Index     : " + $adapter.NetworkAdapter.GetType().Name)
    # Pull native IInfo via reflection since .NetworkId isn't directly exposed.
    $netId = $adapter.NetworkAdapter.NetworkAdapterId.ToString()
    Write-Host ("Adapter GUID        : " + $netId)
    $report = Await($adapter.NetworkReport)

    foreach ($net in $report.AvailableNetworks) {
        $bssids = @()
        foreach ($c in Await($network.ConnectEndpointInformationAsync) { }) { }
        $ap = $net
        $signalBars = $ap.SignalBars
        $channelCenter = $ap.ChannelCenterFrequencyInKilohertz
        $channel = if ($channelCenter) { [int]([double]$channelCenter / 1000 / 1000) } else { 0 }
        $ssid = $ap.Ssid
        $bssid = ($ap.Bssid)
        $auth = $ap.SecuritySettings.NetworkAuthenticationType.ToString()
        $enc  = $ap.SecuritySettings.NetworkEncryptionType.ToString()
        $phy  = $ap.PhyKind.ToString()
        $rssi = $ap.Rssi
        Write-Host ("  SSID: {0,-32}  BSSID: {1,-17}  RSSI:{2,4}dBm  Ch:{3,3}  Auth:{4,-10}  Enc:{5,-10}  Phy:{6}" -f `
            $ssid, $bssid, $rssi, $channel, $auth, $enc, $phy)
    }
}
'''
print(subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", powershell_script], capture_output=True, text=True, timeout=60).stdout)