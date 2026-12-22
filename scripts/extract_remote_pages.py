import sys
from pypdf import PdfReader

r = PdfReader(r'<PROJECT_DIR>\docs\manual_12443_EN_2026.pdf')
out = []
for i, p in enumerate(r.pages):
    t = p.extract_text() or ''
    if any(k in t for k in ['REMOTE CONTROL', 'HCS', 'BOOST', 'NIGHT', 'AUTO COMFORT', 'AUTO HR']):
        out.append(f'===== PAGE {i+1} =====')
        out.append(t)
with open(r'<PROJECT_DIR>\analysis\manual_remote_pages.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('written', len(out), 'lines')
