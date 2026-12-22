import os
import sys
import time
import fitz  # pymupdf

DOCS = r'<PROJECT_DIR>\docs\web_manuals'
EXTRA = [
    r'<PROJECT_DIR>\docs\schemi_collegamento_12443.pdf',
    r'<PROJECT_DIR>\docs\manual_12443_EN_2026.pdf',
]

paths = [os.path.join(DOCS, f) for f in os.listdir(DOCS) if f.lower().endswith('.pdf')]
paths += [p for p in EXTRA if os.path.exists(p)]

for p in paths:
    out = p + '.txt'
    if os.path.exists(out) and os.path.getsize(out) > 2000:
        print('SKIP (exists)', os.path.basename(p))
        continue
    t0 = time.time()
    try:
        doc = fitz.open(p)
        chunks = []
        for i, page in enumerate(doc):
            txt = page.get_text()
            if txt.strip():
                chunks.append(f'--- PAGE {i+1} ---\n{txt}')
        doc.close()
        open(out, 'w', encoding='utf-8', errors='replace').write('\n'.join(chunks))
        print(f'OK {os.path.basename(p)} pages={len(chunks)} bytes={os.path.getsize(out)} {time.time()-t0:.1f}s')
    except Exception as e:
        print('FAIL', os.path.basename(p), e)
