import hashlib

def psk(passphrase: bytes, ssid: bytes) -> str:
    return hashlib.pbkdf2_hmac('sha1', passphrase, ssid, 4096, 32).hex()

variants = {
    'v1_std': psk(b'12345678', b'VORTICE_HRW '),
    'v2_pw_pad12': psk(b'12345678    ', b'VORTICE_HRW '),
    'v3_ssid_nospace': psk(b'12345678', b'VORTICE_HRW'),
    'v4_both_pad': psk(b'12345678    ', b'VORTICE_HRW'),
    'v5_pw_pad16': psk(b'12345678        ', b'VORTICE_HRW '),
    'v6_pw_pad16_ssid_nospace': psk(b'12345678        ', b'VORTICE_HRW'),
}

for name, key in variants.items():
    print(f"{name}: {key}")
