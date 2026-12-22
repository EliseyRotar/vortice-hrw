# ============================================================================
# [2026-09-30 CORRECTION] THIS SCRIPT'S CONCLUSION IS WRONG.
# Device raw bytes "5c 72" inside a JSON string = the standard JSON ESCAPE FOR
# CR (0x0D), NOT a literal backslash + 'r'. The device payload decodes to
# 'S3' + CR (3 bytes; codepoints 0x53 0x33 0x0d, verified in 4 captures).
# Therefore the ORIGINAL tests ('S3\r' -> 5c72) were byte-identical to the
# device, and the "correct_msg" below ('S3\r' as 4-char literal) is the WRONG
# format. See analysis/26_SM_CONTROL_CONTRADICTION.md Q6.
# ============================================================================
import json
# My test sent:
my_msg = json.dumps({'type': 8, 'dest': 0, 'from': 12345678, 'msg': 'S3\r'}, separators=(',', ':'))
my_bytes = my_msg.encode() + b'\x00'
print(f'My test: {my_bytes!r}')
print(f'         hex: {my_bytes.hex()}')
print()

# What the device sent (from raw):
# 22 = '"'  6d7367 = msg  22 = '"'  3a = ':'  22 = '"'  53 = S  33 = 3  5c = '\'  72 = r  22 = '"'
# So device bytes inside: "S3\r" where \r is the JSON escape for CR -> payload = S3 + CR

# [WRONG, kept for historical record] This script claimed the target was 5c5c72.
correct_msg = json.dumps({'type': 8, 'dest': 0, 'from': 12345678, 'msg': 'S3\\r'}, separators=(',', ':'))
correct_bytes = correct_msg.encode() + b'\x00'
# [wrong target, kept for record] print(f'Correct: {correct_bytes!r}')
print(f'         hex: {correct_bytes.hex()}')
print()
print('Diff:')
for i, (a, b) in enumerate(zip(my_bytes, correct_bytes)):
    if a != b:
        print(f'  byte {i}: mine={a:02x} ({chr(a) if 32<=a<127 else "?"}) correct={b:02x} ({chr(b) if 32<=b<127 else "?"})')
