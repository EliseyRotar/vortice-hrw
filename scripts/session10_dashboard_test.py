#!/usr/bin/env python3
"""Test sending S/M via the dashboard's WebSocket as a regular client."""
import asyncio
import json
import aiohttp

async def main():
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect('http://127.0.0.1:8080/ws') as ws:
            # Send set_speed 3
            print('Sending set_speed 3...')
            await ws.send_json({'type': 'set_speed', 'value': 3})
            await asyncio.sleep(2)
            # Get state
            async with session.get('http://127.0.0.1:8080/api/state') as r:
                state = await r.json()
                print('State after set_speed 3:')
                print(json.dumps(state, indent=2))

            await asyncio.sleep(5)

            # Get state again
            async with session.get('http://127.0.0.1:8080/api/state') as r:
                state = await r.json()
                print('State 5s later:')
                print(json.dumps(state, indent=2))

            # Listen for any events
            print('Listening for events 30s...')
            end = asyncio.get_event_loop().time() + 30
            while asyncio.get_event_loop().time() < end:
                try:
                    msg = await asyncio.wait_for(ws.receive(), timeout=5)
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        data = json.loads(msg.data)
                        if data.get('type') == 'state':
                            state = data.get('state', {})
                            if state.get('speed') or state.get('mode') or state.get('events'):
                                print(f"  STATE: speed={state.get('speed')} mode={state.get('mode')}")
                                for e in state.get('events', [])[-5:]:
                                    print(f"    {e}")
                except asyncio.TimeoutError:
                    pass

asyncio.run(main())
