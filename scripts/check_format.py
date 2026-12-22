import re
with open(r'<PROJECT_DIR>\captures\telemetry\raw_frames.log', 'r') as f:
    for i, line in enumerate(f):
        if i < 5:
            print(f'Line {i}: {line!r}')
