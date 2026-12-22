# 11 — VERSION HISTORY CORRELATION

Date: 2026-09-09 (session 6)

## VORTICE HRU app timeline

| Version | Date | Framework | Key changes |
|---------|------|-----------|-------------|
| 2.1.13 | 2024-05-28 | Cordova/Ionic | BRAVO + HRU NETI/EVO support, AWS Mobile Hub |
| 3.0.9 | 2026-06-11 (Play update) | React Native (Expo 55) | "Added support for BRAVO-S sensors and improved stability during device provisioning" |

## Correlation with HRW documentation

| Year | HRW manual | App version | Notes |
|------|-----------|-------------|-------|
| 2021 | COD 5571.084.855 (RH 60/75/90, default 90%) | pre-2.x | app did not support HRW |
| 2024 | — | 2.1.13 | app supports BRAVO + centralized HRU only |
| 2026 | COD 5.671.084.784 (RH 60/75/90, default 75%) | 3.0.9 | app adds BRAVO-S; still no HRW |

## Key finding

The app's "provisioning" improvements (2026 changelog) refer to the
BRAVO-S TI SimpleLink provisioning flow — NOT to the HRW. The HRW
family has never appeared in any app version.

## Product page discrepancy (from session 5)

- Website: RH 50/65/80 (likely marketing error)
- Manuals (2021 + 2026): RH 60/75/90 (default changed 90% → 75%)
- The app contains no HRW humidity threshold values (no HRW support)

## Conclusion

No app version ever supported the HRW MONO EVO family. The version
history confirms the app and the HRW are separate product lines with
no shared software.
