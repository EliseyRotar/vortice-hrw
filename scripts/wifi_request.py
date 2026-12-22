powershell_script = r'''
$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | ? { $_.Name -eq 'AsTask' -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
Function Await($o) { $t = $asTaskGeneric.MakeGenericMethod($o.GetType()); return $t.Invoke($null, @($o)) }

# Request Wi-Fi access (may prompt user on first run)
$accessStat = Await([Windows.Devices.WiFi.WiFiAdapter]::RequestAccessAsync())
Write-Host ("Access status: " + $accessStat)

if ($accessStat -ne 'Allowed') {
    Write-Host "Wi-Fi access denied by user / policy"
    exit 1
}

[Windows.Devices.WiFi.WiFiAdapter,Windows.Devices.WiFi,ContentType=WindowsRuntime] | Out-Null

# Enumerate all wlan interfaces via netsh as the WinRT enumeration often fails for desktop.
# Use 'netsh wlan show interfaces' parsing.
$netsh = netsh wlan show interfaces 2>&1
Write-Host "===== netsh wlan show interfaces ====="
Write-Host $netsh
'''
import subprocess
print(subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", powershell_script], capture_output=True, text=True, timeout=60).stdout)