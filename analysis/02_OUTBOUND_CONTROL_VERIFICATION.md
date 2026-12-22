# 02 — OUTBOUND CONTROL VERIFICATION

Date: 2026-09-10
Status: **NOT TESTABLE IN CURRENT SESSION** (PSK mismatch blocks WiFi connection)

## Prerequisites for live test

1. WiFi connection to VORTICE_HRW `__SSID__` (12-byte padded) restored
2. Software node registered in mesh (NODE_SYNC completed)
3. Time sync active (TIME_SYNC offset < 100ms)
4. Capture all incoming and outgoing packets
5. Physically observe fan motor + LED indicators

## Test procedure (recommended, requires user)

### Step 1: Baseline
- Note current speed and mode (observe fan speed, LED indicators)
- Note last received S/M in app_messages.log
- Set speed to S1 by software (`send_broadcast('S1\r')`)
- Wait 5 seconds
- Observe: did fan reduce speed? did LED 1 light up? did device echo S1?
- Record: outgoing JSON, incoming packets, physical observation

### Step 2: All speeds
- Repeat for S1, S2, S3, S4, S5 (one at a time, 5-10 sec between)
- For each: note physical response, any echo, any other mesh traffic
- Expected: fan speed changes immediately on each command

### Step 3: All modes
- Repeat for M0, M1, M2, M3
- For each: note fan direction (forward/reverse for M1/M2, alternating for M0, paired for M3)
- Note: M3 (Natural Vent) requires multiple units — only the EVEN/ODD configuration determines direction
- Expected: fan direction changes immediately

### Step 4: Repeated commands
- Send S3 ten times in a row
- If device echoes each: confirms symmetric broadcast protocol
- If silent: device processes but doesn't rebroadcast (less common)

### Step 5: Cross-validation
- Send S3 via software, observe physical
- Press physical button, observe mesh broadcast
- Verify both directions produce the same observable effect

## Status

The current session **CANNOT run this experiment** because:
- WiFi PSK mismatch prevents connection to device
- All 11 saved profiles fail with "PSK mismatch suspected"
- The `v1_std` profile (PBKDF2 pre-computed) gives RSSI -71 but still fails 4-way handshake
- The Realtek RTL8188EU WiFi adapter shows the device at 69% signal but association fails

## Inference from existing evidence

**Strong inference that S/M send works:**
- The protocol is **symmetric**: any node can send type 8 BROADCAST, any node can receive
- We have successfully received S1-S5/M0-M3 from the device for hundreds of events
- The application payload format is exactly `S<n>\r` or `M<n>\r`
- painlessMesh source shows `sendBroadcast(TSTRING msg)` and `onReceive(callback)` are the exact APIs for sending and receiving
- There is no access control, authentication, or per-message validation in painlessMesh

**Therefore: if we can establish a TCP connection on port 5555 and complete NODE_SYNC, sending `S3\r` will reach the device's `onReceive` callback. Whether the device's user code then translates this into a motor command is a Vortice implementation detail — but given that the device already broadcasts its OWN S/M changes via this same callback, the receive path exists and the command will be processed.**

The remaining question (Vortice's user code translating received S/M into motor commands) can only be answered with physical observation. **Strongly expected: yes**, but unverified.

## If a future session can connect

```python
import asyncio
from vortice_hrw_client import VorticeMeshNode

async def test():
    node = VorticeMeshNode(node_id=0x12345799, host='10.77.99.1', port=5555)
    await node.connect()
    await node.wait_for_node_sync()  # wait for type 5/6 to complete
    
    # Test 1: S3
    print("Sending S3...")
    await node.send_broadcast('S3\r')
    await asyncio.sleep(5)
    print(f"Last received: {node.last_app_message}")
    # Physical observation by user: fan should be at speed 3
    
    # Test 2: M2 (extract)
    print("Sending M2...")
    await node.send_broadcast('M2\r')
    await asyncio.sleep(5)
    print(f"Last received: {node.last_app_message}")
    # Physical observation: fan should switch to extract direction
    
    # Test 3: S5 (boost)
    print("Sending S5...")
    await node.send_broadcast('S5\r')
    await asyncio.sleep(5)
    # Physical observation: fan at maximum speed
    
    await node.close()

asyncio.run(test())
```

— End —
