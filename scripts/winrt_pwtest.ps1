Add-Type -AssemblyName System.Runtime.WindowsRuntime

$null = [Windows.Devices.WiFi.WiFiAdapter, Windows.Devices.WiFi, ContentType = WindowsRuntime]
$null = [Windows.Security.Credentials.PasswordCredential, Windows.Security.Credentials, ContentType = WindowsRuntime]
$null = [Windows.Devices.WiFi.WiFiReconnectionKind, Windows.Devices.WiFi, ContentType = WindowsRuntime]
$null = [Windows.Devices.WiFi.WiFiConnectionResult, Windows.Devices.WiFi, ContentType = WindowsRuntime]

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
    if ($n.Ssid -like "VORTICE*") { $target = $n }
}
if (-not $target) { Write-Output "VORTICE not found"; exit 1 }

$passwords = @(
    "12345678",
    "12345678    ",
    "12345678 ",
    "12345678`t`t`t`t"
)

foreach ($pw in $passwords) {
    $cred = New-Object Windows.Security.Credentials.PasswordCredential
    $cred.Password = $pw
    $result = Await ($adapter.ConnectAsync($target, [Windows.Devices.WiFi.WiFiReconnectionKind]::Manual, $cred)) ([Windows.Devices.WiFi.WiFiConnectionResult])
    $pwDesc = $pw -replace " ", "[SP]"
    Write-Output "Password [$pwDesc] -> $($result.ConnectionStatus)"
    Start-Sleep -Seconds 3
}
