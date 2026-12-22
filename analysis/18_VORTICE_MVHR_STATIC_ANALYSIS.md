# VORTICE MVHR APK Static Analysis

## Artifact
- Path: `<PROJECT_DIR>\research\vortice_mvhr.apk`
- Size: 10,350,827 bytes
- Type: Android application package
- App label: VORTICE MVHR
- Package: `com.vortice.it.vorticemvhr`
- Version: 1.2.7
- Source: APKCombo mirror of Google Play (Play listing removed July 2026)
- SHA-256: not computed
- Status: VALID ZIP, parses cleanly with `unzip`

## Purpose
From Play Store description (per APKCombo):
"Reading device parameter values, modification of settings, change schedules, updating device software"

## Architecture
- Android-native app (Kotlin, not React Native or Cordova).
- Package root: `com.vortice.it.vorticemvhr`.
- App's actual code lives in `com.plum.pl.econext.*` (Plum Sp. z o.o. "econext" platform, Polish HVAC controller vendor).
- Plum's econext platform is a generic white-label HVAC controller application supporting many Vortice (and other) units via three transports:
  1. Bluetooth Low Energy (BLE GATT)
  2. Modbus (RS-485/TCP)
  3. Wi-Fi provisioning (TI SimpleLink `__SL_P_P.A` style)
- Cloud backend: AWS Amplify + AWS IoT (same Cognito/IoT stack as the VORTICE HRU app, but with Plum's own endpoints).

## Top-level class structure (`com.plum.pl.econext.*`)
- `activities.error.ErrorHandlerActivity`
- `activities.main.MainActivity` + `MainActivityKt`
- `activities.main.modules.*` (~24 modules): AppStart, BluetoothCommandSender, BluetoothCommandStringCreator, BluetoothDeviceStatusEvents, BluetoothResponseParser, Cipher, ConfigurationSnapshot, DataParserAndRecognizer, DialogCircuitSelection, DialogCreator, DialogThermostatPairing, FragmentNavigation, LanguageAndTranslationsManager, ListDataParser, ModifyAndAnimateUI, Permission, ProfileDownloading, ProfileLoading, SoftwareUpdate, ToastMessagesManager, Utilities, WebService
- `data.classes.bluetooth.answers.*` (11 classes): AddComponent, ConfigureComponent, ConfigureComponentPackage, ConfigureComponentProgress, GetComponentsOnBus, GetValues, GetZDConfig, GetZDEvents, RemoveComponent, SoftwareUpdate*
- `data.classes.bluetooth.ble.*` (~9 classes): BleExtensions, BleOperationType, CharacteristicRead/Write, Connect, DescriptorRead/Write, Disable/EnableNotifications, Disconnect, MtuRequest
- `data.classes.bluetooth.utilities.*`: ConnectionEventListener, ConnectionManager
- `data.classes.general.general.ParameterUIDAddress`
- `data.classes.general.languages.Language`, `Translation`
- `data.classes.general.notification.Notification`, `ZDEvent`
- `data.classes.general.profile.*` (~25 classes): ActualValue, AdvancedParameters, BarParam, Condition, ConditionalDestination, EditionScreen, EditionSettings, EditParam, Option, ParamDetails, Parameter, Profile, QuickEdition, Schedule, SetValue, StateDescription, TextParamValueFromDevice, Tile, UserGroup, Visibility
- `data.classes.general.profile.wizard.*` (~9 classes): Wizard, WizardDestination, WizardFloorHeatingZoneValue, WizardInformationValue, WizardParameterSpecial, WizardProcessValue, WizardQuestionDestination, WizardSummaryValue
- `data.classes.managers.*` (~20 managers): AppState, Bluetooth, DialogAndAlert, Fragment, Location, ModbusComponent, NotificationsFiltering, Notifications, Permissions, ProfileDownloading, Regex, SnapshotCreationUpload, Snapshot, SoftwareUpdate, ThermostatPairing, TimeValues, UserType, WifiConnection
- `data.enums.*` (~80 enums): includes `EnumAWSDevicesNames`, `EnumAWSMain`, `EnumBluetoothCommands`, `EnumBluetoothUUID`, `EnumBTModuleUpdateNames`, `EnumCipherKeys`, `EnumClientIDs`, `EnumECOGroupDevicesAddress`, `EnumECOGroupDevicesType`, `EnumGatewayDevicesTypes`, `EnumProtocolType`, `EnumSoftwareUpdateDeviceType`, `EnumVentScheduleSCHIndex`, `EnumVentScheduleWorkMode`, `EnumWebServiceErrorCode`, `EnumWebServiceInvitationStatus`, `EnumWebServicePaths`, `EnumWebServiceUserRole`, `EnumWizardCustomStep`, `EnumWizardStepType`, etc.
- `databinding.*` (auto-generated)
- `R` (resources)
- `ui.adapters.*`
- `ui.fragments.home.regular.*` (~30 fragments): Configuration, Home, UserTypeSelectedDevice, Wizard*, etc.
- `ui.fragments.home.wifi.*` (~50 fragments): WifiConfigurationSnapshot*, WifiEcoNetInstallation, WifiGeneric, WifiManualSetting, WifiOtherDevice, WifiPassword, WifiSchedule, WifiSelectedEcoWifi, WifiSelectedSchedule, WifiServiceSettings*, WifiSettings*, WifiSettingsOther, WifiSoftwareUpdate*, WifiUserSettings, WifiVentSelectedSchedule
- `ui.fragments.notifications.NotificationsFragment`
- `ui.fragments.settings.AppSettingsFragment`

Total classes: 412 (after de-dup).

## Profile system (the actual product targeting)
`assets/profiles/*/profile.txt` — JSON profile loader. Each profile describes a product type, with tiles, parameters, edition screens, etc.

Profiles shipped:
- `coil` — heating coil controller
- `eco_tronic` — EcoTronic heat pump controller (Polish: "@stan_pompy_ciepla" = "heat pump state")
- `evo_tronic` — EvoTronic heat pump controller
- `floor` — underfloor heating controller
- `max` — Vortice MAX unit
- `minimulti` — multi-zone controller
- `modbus_device` — generic Modbus device
- `vent` — VENT decentralized HRU
- `vent_nano` — VENT NANO decentralized HRU
- `wifi` — Wi-Fi provisioning profile
- `xtherm60p` — XTherm thermostat

## VENT NANO profile (`assets/translations/vent_nano/trans_en.txt`)
**VENT NANO is the predecessor product family to VORT HRW MONO EVO** — both are decentralised single-room heat-recovery units with similar modes (supply, extract, recovery, summer, winter, bypass, party, airing, filters, schedules).

But the VENT NANO uses **Plum's Modbus protocol** (parameter names like `u6205`, `u6208`, `u6209`, `u6338`, `u6342`, `u2113`) over RS-485 or Wi-Fi gateway, NOT painlessMesh.

Translation keys include: `tryb1` (Gear 1), `tryb2`, `tryb3`, `auto`, `wentylacja` (ventilation), `temperatura_czerpni` (intake temperature), `temperatura_wyrzutni` (exhaust temperature), `temperatura_nawiewu` (supply temperature), `temperatura_wyciagu` (extraction temperature), `bypass`, `obrotowy` (rotary exchanger), `przeciwpradowy` (counterflow), `tryb_lato_zima` (summer/winter mode), `harmonogramy` (schedules), `filtry_2` (filters), `czujnik_co2` (CO2 sensor), `czujnik_wilgotnosci` (humidity sensor), `przewietrzanie` (airing), `party` (party mode), `wyjscie` (out mode), `wietrzenie` (airing).

This is fundamentally a different protocol stack than HRW MONO EVO 12443's painlessMesh v1.4.x TCP 5555.

## Bundled firmware
`assets/default_software/`
- `scpx/SCP_V_S002.13.bin` (SCP touch panel firmware, "S002.13" build)
- `xcloud/xCLOUD_S002.13.bin` (xCLOUD cloud/Wi-Fi module firmware)
- `xcloud/xCLOUD_Modbus_S002.13.bin` (xCLOUD with Modbus bridge)

xCLOUD is Plum's own Wi-Fi gateway with Modbus. The firmware targets centralised Vortice units with full I/O capability, NOT the HRW MONO EVO.

## Hard-coded protocol constants
From `EnumBluetoothCommands`, `EnumBluetoothUUID`, `EnumProtocolType`, `EnumGatewayDevicesTypes`, `EnumECOGroupDevicesAddress` — full BLE GATT/Modbus register map for EcoTronic, EvoTronic, VENT, VENT NANO, MAX, and XTherm products.

Zero references to:
- `HRW` / `hrw` (as a product code, not a Kotlin class-name suffix)
- `12443` (Vortice article number for HRW MONO EVO)
- `VORT_HR` / `VORT HR` / `VORTICE_HRW` (the device's Wi-Fi AP SSID)
- `painlessMesh` (the mesh library used by HRW 12443's ESP32)
- `5555` (the TCP port)
- `VORT_HR_300` / `NETI` / `FLAT` / `BRAVO` (other Vortice models)
- `S1..S5` / `M0..M3` (the HRW mesh command codes)

The only "HRw" occurrence in the DEX is a randomly-generated Kotlin class name suffix (`Char-xj2QHRw`) inside the Kotlin compiler output, which is incidental.

## No HRW 12443 support — verified by:
1. **Class-name search** (`Lcom/plum/pl/econext/[a-zA-Z/]+;`): no product class names contain HRW, 12443, MONO_EVO, VORT_HR.
2. **Asset profile search** (`assets/profiles/*` and `assets/translations/*`): no HRW-related profile or translation key.
3. **Raw string search** across the entire APK: only one match for `HRW` and it is `Char-xj2QHRw` (a Kotlin compiler-generated suffix). No `12443`, `VORTICE_HRW`, `painlessMesh`, `5555`, `MONO_EVO`, or `VORT_HR` anywhere.
4. **Cloud endpoints** (via class structure analysis): the app uses `EnumWebServicePaths` and `EnumWebServiceParameterNames` to talk to Plum's own cloud (not Vortice's).
5. **Transport**: BLE+Modbus+Wi-Fi-provisioning, no painlessMesh layer.

## Conclusion
**VORTICE MVHR v1.2.7 does not support VORT HRW MONO EVO 12443.**
- It supports Plum's econext platform products: EcoTronic, EvoTronic heat pumps; VENT, VENT NANO decentralised HRUs; XTherm thermostats; floor heating; MAX units.
- It uses BLE + Modbus + Wi-Fi (xCLOUD) + cloud (Plum's backend) — completely different protocol stack from the HRW's ESP32 + painlessMesh v1.4.x + TCP 5555.
- Even though VENT NANO is a decentralised HRU with similar concept to HRW MONO EVO, they are different products with different protocols and different apps.

This confirms the broader conclusion: Vortice has THREE separate mobile apps for THREE separate product lines, and NONE of them target the HRW MONO EVO 12443 family.

— End —
