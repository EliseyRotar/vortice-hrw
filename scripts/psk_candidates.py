import hashlib
import hmac

def pbkdf2_psk(passphrase, ssid):
    return hashlib.pbkdf2_hmac('sha1', passphrase.encode('utf-8'), ssid.encode('utf-8'), 4096, 32).hex()

candidates = {
    'std_pass_std_ssid': ('12345678', 'VORTICE_HRW'),
    'std_pass_pad_ssid': ('12345678', 'VORTICE_HRW '),
    'pad12_pass_pad_ssid': ('12345678    ', 'VORTICE_HRW '),
    'pad12_pass_std_ssid': ('12345678    ', 'VORTICE_HRW'),
    'nullpad_pass_pad_ssid': ('12345678\x00\x00\x00\x00', 'VORTICE_HRW '),
    'nullpad_pass_std_ssid': ('12345678\x00\x00\x00\x00', 'VORTICE_HRW'),
    'pad8_pass_pad_ssid': ('12345678\x20\x20\x20\x20', 'VORTICE_HRW '),
}

for name, (pw, ssid) in candidates.items():
    print(f"{name}: {pbkdf2_psk(pw, ssid)}")
