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

$adapters = Await ([Windows.Devices.WiFi.WiFiAdapter]::FindAllAdaptersAsync()) ([System.Collections.Generic.IReadOnlyList[Windows.Devices.WiFi.WiFiAdapter]])
$adapter = $null
foreach ($a in $adapters) {
    if ($a.NetworkAdapter.NetworkAdapterId -eq [guid]"b1825460-fe82-42e9-b79e-ad7c3d444f6f") { $adapter = $a }
}
if (-not $adapter) { Write-Output "Realtek adapter not found"; exit 1 }

AwaitAction ($adapter.ScanAsync())
Start-Sleep -Seconds 10

$target = $null
foreach ($n in $adapter.NetworkReport.AvailableNetworks) {
    if ($n.Ssid -like "VORTICE*") {
        $bytes = [System.Text.Encoding]::UTF8.GetBytes($n.Ssid)
        $hex = ($bytes | ForEach-Object { $_.ToString("X2") }) -join " "
        Write-Output ("SSID=[{0}] len={1} hex={2} bssid={3}" -f $n.Ssid, $n.Ssid.Length, $hex, $n.Bssid)
        $target = $n
    }
}

if (-not $target) { Write-Output "VORTICE not found"; exit 1 }

$cred = New-Object Windows.Security.Credentials.PasswordCredential
$cred.Password = "12345678"

$result = Await ($adapter.ConnectAsync($target, [Windows.Devices.WiFi.WiFiReconnectionKind]::Manual, $cred)) ([Windows.Devices.WiFi.WiFiConnectionResult])
Write-Output "ConnectionStatus: $($result.ConnectionStatus)"
