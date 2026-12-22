param(
    [string]$ProfileName
)

netsh wlan delete profile name="$ProfileName" interface="WiFi 2" 2>$null | Out-Null
netsh wlan add profile filename="scripts\profiles\$ProfileName.xml" interface="WiFi 2" | Out-Null
netsh wlan show networks mode=bssid interface="WiFi 2" | Out-Null
netsh wlan connect name="$ProfileName" interface="WiFi 2" | Out-Null
Start-Sleep -Seconds 20
$state = netsh wlan show interfaces | Select-String -Pattern "Name|State|SSID|BSSID|Signal|Authentication|Cipher"
$state
