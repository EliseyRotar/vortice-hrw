# 12 — SECURITY FINDINGS

Date: 2026-09-09 (session 6)

## VORTICE HRU app security assessment (safe analysis only)

### Hardcoded secrets (SOURCE VERIFIED)

- AWS Cognito Identity Pool ID: eu-west-1:3ebaf99b-0a3f-4724-9973-3d9ae3452162 (v3.0.9)
- AWS Cognito User Pool ID: eu-west-1_o3z4nEq5K
- AWS User Pool Web Client ID: 349rijroa56vbe1olscdljqj2k
- AWS IoT MQTT endpoint: aesw5zvmf4b6f-ats.iot.eu-west-1.amazonaws.com
- 6 API Gateway endpoints (prod-vortice-pro-*)
- v2.1.13: Cognito pool eu-west-1:e8cd98f6-d697-4bab-a3fc-3eefcf769299,
  user pool eu-west-1_I3K0IgX94, web client 3bbg6jemmajfn4v3is0cpuq03q

These are standard AWS Mobile Hub/Amplify client-side identifiers
(identity pool IDs are public by design; access is gated by Cognito
authentication). Not exploitable secrets by themselves.

### Local provisioning security (BRAVO devices)

- HTTP cleartext (usesCleartextTraffic: true)
- No authentication on the TI SimpleLink provisioning API
- Any device on the SoftAP can read /hello and push WiFi credentials
- This is a known TI SimpleLink provisioning model weakness

### Applicability to HRW 12443

The HRW has its own security posture (from sessions 1-5):
- WPA2-PSK with factory-fixed 12-byte-padded credentials
- No application authentication on TCP 5555
- Any node completing the painlessMesh handshake can command S/M
- Replay and source spoofing possible (no timestamps, no validation)
- Impact limited to speed/mode (no destructive commands exist)

### Conclusion

The app's security weaknesses (cleartext provisioning, public AWS IDs)
do not affect the HRW. The HRW's own weaknesses (no app auth, replay)
remain as documented in ULTIMATE_CAPABILITY_MATRIX.md.
