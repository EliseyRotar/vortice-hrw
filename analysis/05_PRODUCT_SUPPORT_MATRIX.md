# 05 — PRODUCT SUPPORT MATRIX

Date: 2026-09-09 (session 6)

## Which products does the VORTICE HRU app support?

| Product family | modelType | modelVersion | In app? | Evidence |
|----------------|-----------|--------------|---------|----------|
| BRAVO MONO | "M" | — | YES | DeviceModelTypeEnum.Mono, mono.png assets |
| BRAVO QUADRO | "Q" | — | YES | DeviceModelTypeEnum.Quadro, quadro.png |
| BRAVO-S sensor | "S" | — | YES (added 2026) | DeviceModelTypeEnum.Sensore, sensor.png, BravoSListPage |
| VORT HR 300 NETI (centralized HRU) | "H" | "NETI" | YES | isDeviceTypeHRU + ModelVersion.NETI |
| VORT HR FLAT EVO (centralized HRU) | "H" | "EVO" | YES | isDeviceTypeFLATEVO + ModelVersion.EVO |
| VORT HRW 30/40/60 MONO EVO (12441-12444, 12431/12432) | — | — | **NO** | zero string matches in both APKs |
| VORT HRW MONO EVO HCS (12436/12437) | — | — | **NO** | zero string matches |

## Naming convention (SOURCE VERIFIED)

Device label = BRAVO_<M|Q|H|S>_<MAC last 4 digits>
(comment in code: "pattern --> BRAVO_<M = mono|Q = quadro>_<MAC last 4 digits>")

## Conclusion

The VORTICE HRU app supports the BRAVO ecosystem and the CENTRALIZED
HRU line. The DECENTRALIZED HRW MONO EVO family (including 12443) is
completely absent from the app.
