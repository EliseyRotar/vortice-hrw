Add-Type -AssemblyName System.Runtime.WindowsRuntime

$null = [Windows.Devices.WiFi.WiFiAdapter, Windows.Devices.WiFi, ContentType = WindowsRuntime]
$null = [Windows.Security.Credentials.PasswordCredential, Windows.Security.Credentials, ContentType = WindowsRuntime]
$null = [Windows.Devices.WiFi.WiFiReconnectionKind, Windows.Devices.WiFi, ContentType = WindowsRuntime]
$null = [Windows.Devices.WiFi.WiFiConnectionResult, Windows.Devices.WiFi, ContentType = WindowsRuntime]
$null = [Windows.Devices.WiFi.WiFiAccessStatus, Windows.Devices.WiFi, ContentType = WindowsRuntime]

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$asTaskAction = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]

function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}

function AwaitAction($WinRtTask) {
    $netTask = $asTaskAction.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
}

$access = Await ([Windows.Devices.WiFi.WiFiAdapter]::RequestAccessAsync()) ([Windows.Devices.WiFi.WiFiAccessStatus])
Write-Output "Access: $access"

$adapters = Await ([Windows.Devices.WiFi.WiFiAdapter]::FindAllAdaptersAsync()) ([System.Collections.Generic.IReadOnlyList[Windows.Devices.WiFi.WiFiAdapter]])
Write-Output "Adapters: $($adapters.Count)"

$targetGuid = [guid]"b1825460-fe82-42e9-b79e-ad7c3d444f6f"
$adapter = $null
foreach ($a in $adapters) {
    if ($a.NetworkAdapter.NetworkAdapterId -eq $targetGuid) { $adapter = $a }
}
if (-not $adapter) { Write-Output "Realtek adapter not found"; exit 1 }

AwaitAction ($adapter.ScanAsync())
Start-Sleep -Seconds 12

$found = $false
foreach ($n in $adapter.NetworkReport.AvailableNetworks) {
    $line = "{0} | {1} | {2} dBm | {3} | {4}" -f $n.Ssid, $n.Bssid, $n.NetworkRssiInDecibelMilliwatts, $n.SecuritySettings.NetworkAuthenticationType, $n.SecuritySettings.NetworkEncryptionType
    Write-Output $line
    if ($n.Ssid -eq "VORTICE_HRW") { $found = $true; $network = $n }
}

if (-not $found) { Write-Output "VORTICE_HRW not in scan results"; exit 1 }

$cred = New-Object Windows.Security.Credentials.PasswordCredential
$cred.Password = "12345678"

$result = Await ($adapter.ConnectAsync($network, [Windows.Devices.WiFi.WiFiReconnectionKind]::Manual, $cred)) ([Windows.Devices.WiFi.WiFiConnectionResult])
Write-Output "ConnectionStatus: $($result.ConnectionStatus)"
