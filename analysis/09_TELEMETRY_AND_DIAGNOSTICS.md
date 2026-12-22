# 09 — TELEMETRY AND DIAGNOSTICS

Date: 2026-09-09 (session 6)

## Telemetry in the VORTICE HRU app (cloud, SOURCE VERIFIED)

Device detail fields (from cloud GET device status):
- Speed, Mode
- aqi (air quality index)
- co2, pm10, pm25
- temp (temperature)
- voc (VOC concentration, 0-800+ scale)
- hcs (humidity, 4-digit value, /100 = %RH)
- alertBYPASS, alertNOFROST
- filtersAlarm

These are delivered via AWS IoT MQTT from the DEVICE to the CLOUD,
then fetched by the app via REST. This applies to:
- BRAVO MONO/QUADRO (VOC, temp, humidity)
- BRAVO-S (aqi, co2, pm10, pm25, temp, humidity)
- HRU NETI/EVO (bypass/nofrost alarms, filters)

## Applicability to HRW 12443

The HRW 12443:
- has NO cloud connection (isolated AP, no internet path)
- has NO MQTT client
- has NO TI SimpleLink
- its sensors (RH, temp, light) are consumed locally by Auto HR% /
  Auto Comfort / Auto Night and never leave the device (verified in
  sessions 3-5: no telemetry over the mesh)

## Conclusion

The app's telemetry model (device → AWS IoT → cloud → app) is
architecturally incompatible with the HRW 12443. No telemetry path
exists for the HRW, and the app provides none.

## Diagnostics

The app has no local diagnostics interface. All diagnostics are
cloud-side (device state: PAIRING/WORKING/OFFLINE/FAILURE/CANCELLED).
