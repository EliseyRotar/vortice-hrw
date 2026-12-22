import hashlib
import os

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

template = """<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
	<name>{name}</name>
	<SSIDConfig>
		<SSID>
			<hex>564F52544943455F48525720</hex>
			<name>VORTICE_HRW </name>
		</SSID>
	</SSIDConfig>
	<connectionType>ESS</connectionType>
	<connectionMode>manual</connectionMode>
	<MSM>
		<security>
			<authEncryption>
				<authentication>WPA2PSK</authentication>
				<encryption>AES</encryption>
				<useOneX>false</useOneX>
			</authEncryption>
			<sharedKey>
				<keyType>networkKey</keyType>
				<protected>false</protected>
				<keyMaterial>{psk}</keyMaterial>
			</sharedKey>
		</security>
	</MSM>
</WLANProfile>
"""

os.makedirs('scripts/profiles', exist_ok=True)
for name, key in variants.items():
    with open(f'scripts/profiles/{name}.xml', 'w') as f:
        f.write(template.format(name=name, psk=key))
    print(f"wrote {name}.xml")
