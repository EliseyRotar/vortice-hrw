# 03 — BRAVO-S PROVISIONING ANALYSIS

Date: 2026-09-09 (session 6)
Source: v2.1.13 main.js (FwHelper, ProvisioningFormPage,
ProvisioningBravosFormPage, BravosBonjourServiceListPage,
DeviceRegisterPage, HotspotHelper, BonjourHelper) + v3.0.9 bundle

## Provisioning state machine (SOURCE VERIFIED)

```
1. DISCOVERY (two paths):
   a. WiFi scan: HotspotHelper.scanVorticeWifi() filters SSIDs starting
      with "VORTICE" (WIFI_SSID_VTX_PREFIX = 'VORTICE')
   b. mDNS: BonjourHelper.watch('_vtx-iot._tcp.', 'local.') — finds
      already-provisioned devices on the home network

2. CONNECT: phone joins the device's SoftAP (SSID VORTICE_*)

3. IDENTIFY: GET http://<gateway>/hello
   → { macAddress, serialNumber, modelType ("M"/"Q"/"H"/"S"),
       modelVersion, firmwareVersion, maxSpeed, provJSON }

4. SET NAME: POST /api/1/netapp/set_urn  (param __SL_P_S.B)

5. SEND WIFI CREDENTIALS: POST /api/1/wlan/profile_add
   params: __SL_P_P.A (SSID), __SL_P_P.C (key), __SL_P_P.B (security),
   __SL_P_P.D (priority)

6. CONFIRM: POST /api/1/wlan/confirm_req

7. DEVICE REBOOTS, joins home WiFi

8. REDISCOVER via mDNS (_vtx-iot._tcp.)

9. REGISTER: cloud API POST /vortice/phone-pairing + device create

10. MQTT CONFIG: POST /mqtt_config with systemId, deviceId, macAddress,
    topic, certificatePem, privateKey → device connects to AWS IoT

11. VERIFY: poll cloud system status until device appears WORKING
```

## Protocol identification

The local device API is the **Texas Instruments SimpleLink provisioning
API** (SOURCE VERIFIED by exact endpoint/parameter match):

- /api/1/wlan/profile_add with __SL_P_P.* parameters
- /api/1/wlan/confirm_req
- /api/1/wlan/en_ap_scan
- /api/1/netapp/set_urn
- /param_cfg_result.txt
- /param_device_name.txt

This is the standard TI CC3xxx SimpleLink WiFi provisioning HTTP API.
The BRAVO/BRAVO-S devices use a TI SimpleLink WiFi module (not ESP32).

## What this means for HRW 12443

- The HRW 12443 uses an ESP32 with painlessMesh (SOURCE VERIFIED,
  sessions 1-5). It does NOT use TI SimpleLink.
- The provisioning framework in VORTICE HRU is TI-SimpleLink-specific
  and CANNOT apply to the HRW ESP32.
- The ESP_7B4D63 transient SSID on the HRW is the ESP32 Arduino core
  default softAP name (ESP_ + MAC suffix), NOT the VORTICE_* SoftAP
  pattern used by BRAVO devices. The app would never match it
  (WIFI_SSID_VTX_PREFIX = 'VORTICE').

## Classification

BRAVO-S provisioning: TI SimpleLink HTTP API + mDNS + AWS IoT.
HRW 12443 provisioning: NONE (no provisioning interface exists on the
HRW; the mesh SSID is fixed at factory).

The provisioning frameworks are UNRELATED (different silicon, different
protocol, different SSID pattern).
