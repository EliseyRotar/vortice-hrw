import re
with open(r'<PROJECT_DIR>\captures\telemetry\raw_frames.log', 'r') as f:
    for i, line in enumerate(f):
        if '1367035235' in line and '"type":5' in line:
            print(f'Line {i}: {line[:200]}')
            if i > 5:
                break
