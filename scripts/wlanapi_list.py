"""List visible networks via wlanapi. No scan trigger. With timeouts."""
import ctypes
from ctypes import wintypes
import sys

Wlanapi = ctypes.WinDLL("wlanapi.dll")
Wlanapi.WlanOpenHandle.restype = wintypes.DWORD
Wlanapi.WlanEnumInterfaces.restype = wintypes.DWORD
Wlanapi.WlanGetAvailableNetworkList.restype = wintypes.DWORD
Wlanapi.WlanFreeMemory.restype = wintypes.DWORD
Wlanapi.WlanCloseHandle.restype = wintypes.DWORD

WLAN_MAX_NAME_LENGTH = 256
DOT11_SSID_MAX_LENGTH = 32
WLAN_API_VERSION_2_0 = 2

class GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", ctypes.c_ulong),
        ("Data2", ctypes.c_ushort),
        ("Data3", ctypes.c_ushort),
        ("Data4", ctypes.c_ubyte * 8),
    ]

class DOT11_SSID(ctypes.Structure):
    _fields_ = [
        ("uSSIDLength", ctypes.c_ulong),
        ("ucSSID", ctypes.c_ubyte * DOT11_SSID_MAX_LENGTH),
    ]

class WLAN_INTERFACE_INFO(ctypes.Structure):
    _fields_ = [
        ("InterfaceGuid", GUID),
        ("strInterfaceDescription", ctypes.c_wchar * WLAN_MAX_NAME_LENGTH),
        ("isState", ctypes.c_uint),
        ("dwLinkQuality", ctypes.c_ulong),
    ]

class WLAN_INTERFACE_INFO_LIST(ctypes.Structure):
    _fields_ = [
        ("dwNumberOfItems", ctypes.c_ulong),
        ("dwIndex", ctypes.c_ulong),
        ("InterfaceInfo", WLAN_INTERFACE_INFO * 1),
    ]

class WLAN_AVAILABLE_NETWORK(ctypes.Structure):
    _fields_ = [
        ("strProfileName", ctypes.c_wchar * WLAN_MAX_NAME_LENGTH),
        ("dot11Ssid", DOT11_SSID),
        ("dot11BssType", ctypes.c_uint),
        ("uNumberOfBssids", ctypes.c_ulong),
        ("bNetworkConnectable", ctypes.c_uint),
        ("wlanNotConnectableReason", ctypes.c_uint),
        ("uNumberOfPhyTypes", ctypes.c_ulong),
    ]

ClientHandle = wintypes.DWORD()
NegotiatedVersion = wintypes.DWORD()
ret = Wlanapi.WlanOpenHandle(WLAN_API_VERSION_2_0, None,
                             ctypes.byref(NegotiatedVersion),
                             ctypes.byref(ClientHandle))
print(f"WlanOpenHandle ret={ret} ver={NegotiatedVersion.value}")
if ret != 0:
    sys.exit(1)

ppIfList = ctypes.c_void_p()
ret = Wlanapi.WlanEnumInterfaces(ClientHandle, None, ctypes.byref(ppIfList))
print(f"WlanEnumInterfaces ret={ret}")
if ret != 0:
    Wlanapi.WlanCloseHandle(ClientHandle, None)
    sys.exit(1)

n = ctypes.c_ulong.from_address(ppIfList.value).value
print(f"Interfaces: {n}")
iface_size = ctypes.sizeof(WLAN_INTERFACE_INFO)
ifaces = []
for i in range(n):
    base = ppIfList.value + 8 + i * iface_size
    iface = WLAN_INTERFACE_INFO.from_address(base)
    ifaces.append((iface, GUID.from_address(ctypes.addressof(iface.InterfaceGuid))))
    print(f"  [{i}] '{iface.strInterfaceDescription}' state={iface.isState}")

# Get available networks per interface. Flags=0 (no connect even if profile).
for i, (iface, g) in enumerate(ifaces):
    ppNet = ctypes.c_void_p()
    ret = Wlanapi.WlanGetAvailableNetworkList(ClientHandle, ctypes.byref(g),
                                              0, None, ctypes.byref(ppNet))
    print(f"WlanGetAvailableNetworkList iface {i} ret={ret}")
    if ret != 0 or not ppNet.value:
        continue
    count = ctypes.c_ulong.from_address(ppNet.value).value
    print(f"  Networks visible: {count}")
    cur = ppNet.value + 8
    fixed_size = 0
    for fname, ftype in WLAN_AVAILABLE_NETWORK._fields_:
        try: fixed_size += ctypes.sizeof(ftype)
        except TypeError: pass
    # Variable part per entry: dot11PhyTypes[uNumberOfPhyTypes] + BOOL + ULONG + BOOL + DWORD + wchar[256]
    SEC_BYTES = WLAN_MAX_NAME_LENGTH * 2
    for k in range(count):
        net = WLAN_AVAILABLE_NETWORK.from_address(cur)
        var_off = fixed_size
        var_off += net.uNumberOfPhyTypes * 4
        var_off += 4  # bMorePhyTypes
        sigq = ctypes.c_uint.from_address(cur + var_off).value; var_off += 4
        bSec = ctypes.c_uint.from_address(cur + var_off).value; var_off += 4
        flags = ctypes.c_uint.from_address(cur + var_off).value; var_off += 4
        sec_buf = (ctypes.c_wchar * WLAN_MAX_NAME_LENGTH).from_address(cur + var_off)
        security = sec_buf.value
        ssid_bytes = bytes(net.dot11Ssid.ucSSID[:net.dot11Ssid.uSSIDLength])
        try: ssid = ssid_bytes.decode("utf-8")
        except Exception: ssid = ssid_bytes.decode("latin-1", errors="replace")
        entry_size = fixed_size + net.uNumberOfPhyTypes * 4 + 16 + SEC_BYTES
        flags_str = []
        if flags & 1: flags_str.append("CONNECTED")
        if flags & 2: flags_str.append("HAS_PROFILE")
        if flags & 4: flags_str.append("CONNECTING")
        print(f"    [{k}] SSID='{ssid}' sig={sigq:3}/100 flags={','.join(flags_str) or '-'} bSec={bSec} sec='{security}' profile='{net.strProfileName}' connectable={net.bNetworkConnectable}")
        cur += entry_size
    Wlanapi.WlanFreeMemory(ppNet)

Wlanapi.WlanCloseHandle(ClientHandle, None)
print("Done.")