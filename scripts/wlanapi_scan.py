# Direct WlanEnumInterfaces + WlanGetAvailableNetworkList via wlanapi.dll
# This bypasses the netsh/Location gate at the API layer.
import ctypes
from ctypes import wintypes
import struct

Wlanapi = ctypes.WinDLL("wlanapi.dll")

# Constants
WLAN_API_VERSION_2_0 = 2

ERROR_SUCCESS = 0
WLAN_AVAILABLE_NETWORK_CONNECTED = 1
WLAN_AVAILABLE_NETWORK_HAS_PROFILE = 2

DOT11_SSID_MAX_LENGTH = 32
WLAN_MAX_NAME_LENGTH = 256

# --- Open handle ---
ClientHandle = wintypes.DWORD()
NegotiatedVersion = wintypes.DWORD()
pdwNegotiatedVersion = ctypes.pointer(NegotiatedVersion)
pClientHandle = ctypes.pointer(ClientHandle)
ret = Wlanapi.WlanOpenHandle(
    WLAN_API_VERSION_2_0, None, pdwNegotiatedVersion, pClientHandle
)
print(f"WlanOpenHandle ret={ret} handle={ClientHandle.value} ver={NegotiatedVersion.value}")
if ret != ERROR_SUCCESS:
    print("Cannot open WLAN handle")
    raise SystemExit(1)

# --- Enum interfaces ---
# WLAN_INTERFACE_INFO_LIST layout:
#   DWORD dwNumberOfItems
#   DWORD dwIndex
#   WLAN_INTERFACE_INFO InterfaceInfo[dwNumberOfItems]
# WLAN_INTERFACE_INFO:
#   GUID InterfaceGuid (16 bytes)
#   WCHAR strInterfaceDescription[WLAN_MAX_NAME_LENGTH]
#   WLAN_INTERFACE_STATE isState
#   DWORD dwLinkQuality (relative, not RSSI)
class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", ctypes.c_ulong),
        ("Data2", ctypes.c_ushort),
        ("Data3", ctypes.c_ushort),
        ("Data4", ctypes.c_ubyte * 8),
    ]

class WLAN_INTERFACE_INFO(ctypes.Structure):
    _fields_ = [
        ("InterfaceGuid", GUID),
        ("strInterfaceDescription", ctypes.c_wchar * WLAN_MAX_NAME_LENGTH),
        ("isState", ctypes.c_uint),
        ("iLinkQuality", ctypes.c_int),  # actually DWORD but harmless
    ]

class WLAN_INTERFACE_INFO_LIST(ctypes.Structure):
    _fields_ = [
        ("dwNumberOfItems", ctypes.c_ulong),
        ("dwIndex", ctypes.c_ulong),
        ("InterfaceInfo", WLAN_INTERFACE_INFO * 1),
    ]

ppInterfaceList = ctypes.c_void_p()
ret = Wlanapi.WlanEnumInterfaces(ClientHandle, None, ctypes.byref(ppInterfaceList))
print(f"WlanEnumInterfaces ret={ret}")
if ret != ERROR_SUCCESS:
    Wlanapi.WlanCloseHandle(ClientHandle, None)
    raise SystemExit(1)

# Read count
ptr = ppInterfaceList.value
n = ctypes.c_ulong.from_address(ptr).value
print(f"Interfaces: {n}")

interfaces = []
WLAN_INTERFACE_INFO_SIZE = ctypes.sizeof(WLAN_INTERFACE_INFO)
for i in range(n):
    base = ptr + 8 + i * WLAN_INTERFACE_INFO_SIZE
    iface = WLAN_INTERFACE_INFO.from_address(base)
    interfaces.append(iface)
    print(f"  [{i}] {iface.strInterfaceDescription} state={iface.isState}")

# --- For each interface, list available networks ---
# DOT11_SSID: u32 uSSIDLength; u8 ucSSID[DOT11_SSID_MAX_LENGTH]
class DOT11_SSID(ctypes.Structure):
    _fields_ = [
        ("uSSIDLength", ctypes.c_ulong),
        ("ucSSID", ctypes.c_ubyte * DOT11_SSID_MAX_LENGTH),
    ]

# WLAN_AVAILABLE_NETWORK: many fields. We'll read enough to get SSID, flags, signal, profile name, security
class WLAN_AVAILABLE_NETWORK(ctypes.Structure):
    _fields_ = [
        ("strProfileName", ctypes.c_wchar * WLAN_MAX_NAME_LENGTH),
        ("dot11Ssid", DOT11_SSID),
        ("dot11BssType", ctypes.c_uint),
        ("uNumberOfBssids", ctypes.c_ulong),
        ("bNetworkConnectable", ctypes.c_uint),
        ("wlanNotConnectableReason", ctypes.c_uint),
        ("uNumberOfPhyTypes", ctypes.c_ulong),
        # The remaining fields are variable-length arrays — we read SSID/flags/profile manually via offsets
    ]

class WLAN_AVAILABLE_NETWORK_LIST(ctypes.Structure):
    _fields_ = [
        ("dwNumberOfItems", ctypes.c_ulong),
        ("dwIndex", ctypes.c_ulong),
        ("Network", WLAN_AVAILABLE_NETWORK * 1),
    ]

# The fixed part of WLAN_AVAILABLE_NETWORK ends after wNumberOfPhyTypes.
# After that come: dot11PhyTypes[uNumberOfPhyTypes], bMorePhyTypes,
# wlanSignalQuality, bSecurityEnabled, dwFlags, strSecurity
# Variable sizes; let's compute the offset by sizing fixed part + reading remainder manually.

fixed_size = 0
for fname, ftype in WLAN_AVAILABLE_NETWORK._fields_:
    # arrays have size 0 in ctypes; treat them via ctypes.sizeof of one element * count when needed
    try:
        fixed_size += ctypes.sizeof(ftype)
    except TypeError:
        # variable-length array fallback — treat as 0 here
        pass

# Layout of the variable part:
# dot11PhyTypes[ uNumberOfPhyTypes ]  (DOT11_PHY_TYPE each 4 bytes)
# BOOL  bMorePhyTypes                 (4 bytes)
# ULONG wlanSignalQuality             (4 bytes)
# BOOL  bSecurityEnabled              (4 bytes)
# DWORD dwFlags                       (4 bytes)
# WCHAR strSecurity[WLAN_MAX_NAME_LENGTH]   (256 * 2 bytes)

PHY_SIZE = 4
SEC_SIZE = WLAN_MAX_NAME_LENGTH * 2

def parse_one(ptr_base):
    # Recompute fixed fields from base (we already have the structure)
    obj = WLAN_AVAILABLE_NETWORK.from_address(ptr_base)
    phy_count = obj.uNumberOfPhyTypes
    # Start of variable part:
    var_off = fixed_size
    # skip phy_count * 4
    var_off += phy_count * PHY_SIZE
    # read remaining
    bMore = ctypes.c_uint.from_address(ptr_base + var_off).value; var_off += 4
    sigq  = ctypes.c_uint.from_address(ptr_base + var_off).value; var_off += 4
    bSec  = ctypes.c_uint.from_address(ptr_base + var_off).value; var_off += 4
    flags = ctypes.c_uint.from_address(ptr_base + var_off).value; var_off += 4
    # Read wchar string of 256 chars from ptr_base + var_off
    sec_buf = (ctypes.c_wchar * WLAN_MAX_NAME_LENGTH).from_address(ptr_base + var_off)
    security = sec_buf.value
    # total entry size: fixed + phy_count*4 + 16 + SEC_SIZE
    entry_size = fixed_size + phy_count * PHY_SIZE + 16 + SEC_SIZE
    return obj, bMore, sigq, bSec, flags, security, entry_size

# WLAN_AVAILABLE_NETWORK_LIST_HEADER: dwNumberOfItems + dwIndex
LIST_HDR_SIZE = 8

# Trigger a scan first
for i, iface in enumerate(interfaces):
    iface_guid_str = ctypes.string_at(
        ctypes.addressof(iface.InterfaceGuid), 16
    ).hex()
    # Trigger scan (best effort)
    g = iface.InterfaceGuid
    # The function signature: DWORD WlanScan(HANDLE hClientHandle, const GUID *pInterfaceGuid, const DOT11_SSID *pDot11Ssid, const WLAN_RAW_DATA *pIeData, pReserved)
    class _GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", ctypes.c_ulong),
            ("Data2", ctypes.c_ushort),
            ("Data3", ctypes.c_ushort),
            ("Data4", ctypes.c_ubyte * 8),
        ]
    g2 = _GUID.from_address(ctypes.addressof(g))
    try:
        ret = Wlanapi.WlanScan(ClientHandle, ctypes.byref(g2), None, None, None)
        print(f"  WlanScan iface {i}: ret={ret}")
    except Exception as e:
        print(f"  WlanScan iface {i} failed: {e}")

import time
time.sleep(3)

for i, iface in enumerate(interfaces):
    g = iface.InterfaceGuid
    ppNetList = ctypes.c_void_p()
    g2 = GUID.from_address(ctypes.addressof(iface.InterfaceGuid))
    ret = Wlanapi.WlanGetAvailableNetworkList(
        ClientHandle, ctypes.byref(g2), 0x00000002, None, ctypes.byref(ppNetList)
    )
    print(f"WlanGetAvailableNetworkList iface {i}: ret={ret}")
    if ret != ERROR_SUCCESS:
        continue
    nlist = ppNetList.value
    count = ctypes.c_ulong.from_address(nlist).value
    print(f"  Networks: {count}")
    cur = nlist + LIST_HDR_SIZE
    for k in range(count):
        obj, bMore, sigq, bSec, flags, security, entry_size = parse_one(cur)
        # SSID
        ssid_bytes = bytes(obj.dot11Ssid.ucSSID[:obj.dot11Ssid.uSSIDLength])
        try:
            ssid = ssid_bytes.decode("utf-8")
        except Exception:
            ssid = ssid_bytes.decode("latin-1", errors="replace")
        flags_str = []
        if flags & 1: flags_str.append("CONNECTED")
        if flags & 2: flags_str.append("HAS_PROFILE")
        profile = obj.strProfileName
        print(f"    [{k}] SSID='{ssid}' signal={sigq:3}/100 flags={','.join(flags_str) or '-'} bSec={bSec} sec='{security}' profile='{profile}'")
        cur += entry_size
    Wlanapi.WlanFreeMemory(ppNetList)

Wlanapi.WlanCloseHandle(ClientHandle, None)
print("Done.")