import os

targets = [
    r'<PROJECT_DIR>\analysis\FINAL_CAPABILITY_MATRIX.md',
    r'<PROJECT_DIR>\analysis\MASTER_CAPABILITY_MATRIX.md',
    r'<PROJECT_DIR>\analysis\ULTIMATE_CAPABILITY_MATRIX.md',
    r'<PROJECT_DIR>\analysis\STATE_MACHINE_V2.md',
    r'<PROJECT_DIR>\analysis\RESEARCH_AUDIT_V2.md',
    r'<PROJECT_DIR>\analysis\17_EVIDENCE_MAP.md',
    r'<PROJECT_DIR>\analysis\02_OUTBOUND_CONTROL_FINAL.md',
    r'<PROJECT_DIR>\analysis\24_SESSION9_LIVE_TEST.md',
]

banner = (
    "> **[CORRECTED 2026-09-30]** Claims in this document labeled "
    "\"EXPERIMENTALLY VERIFIED\" for mesh **control** (S/M \u2192 physical reaction) "
    "are superseded by `analysis/26_SM_CONTROL_CONTRADICTION.md`: the 05/09 evidence "
    "is anecdotal/confounded (no device echo anywhere in any capture; the dashboard "
    "\"end-to-end\" corroboration was a self-capture from=0x12345750). Mesh TX "
    "read-only stands as **STRONGLY SUPPORTED**, not verified; the 5-minute blinded "
    "S1\u2192S5 pattern test remains open (HUMAN ACTION REQUIRED). Sessions 9\u201312 "
    "\"correct wire format\" premise is inverted: device sends `S<n>`+CR = wire "
    "`5c 72` (one backslash + r = JSON escape for CR), not `5c 5c 72`; both variants "
    "still drew 0 responses.\n\n"
)

for p in targets:
    if not os.path.exists(p):
        print('MISSING', p)
        continue
    txt = open(p, encoding='utf-8').read()
    if 'CORRECTED 2026-09-30' in txt:
        print('ALREADY', os.path.basename(p))
        continue
    lines = txt.splitlines(keepends=True)
    i = 0
    while i < len(lines) and not lines[i].startswith('#'):
        i += 1
    j = i + 1
    while j < len(lines) and lines[j].strip() == '':
        j += 1
    lines.insert(j, banner)
    open(p, 'w', encoding='utf-8', newline='').write(''.join(lines))
    print('BANNERED', os.path.basename(p))
