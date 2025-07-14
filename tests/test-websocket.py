#!/usr/bin/env python3
"""Test WebSocket connectivity for Icon Extractor Lite"""

import asyncio
import websockets
import json
import sys

async def test_websocket():
    """Test WebSocket connection and functionality"""
    ws_url = "ws://localhost:8000/ws"
    
    print(f"🔌 Connecting to WebSocket at {ws_url}...")
    
    try:
        async with websockets.connect(ws_url) as websocket:
            print("✅ WebSocket connected successfully!")
            
            # Send a test message
            test_message = "ping"
            await websocket.send(test_message)
            print(f"📤 Sent: {test_message}")
            
            # Wait for response
            response = await websocket.recv()
            response_data = json.loads(response)
            print(f"📥 Received: {response_data}")
            
            # Test job-specific WebSocket
            job_id = "test-job-123"
            job_ws_url = f"ws://localhost:8000/api/v1/ws/extractions/{job_id}"
            
            print(f"\n🔌 Testing job-specific WebSocket at {job_ws_url}...")
            async with websockets.connect(job_ws_url) as job_ws:
                print("✅ Job WebSocket connected successfully!")
                
                # Wait for initial status
                status = await job_ws.recv()
                print(f"📥 Initial job status: {json.loads(status)}")
                
            print("\n✨ All WebSocket tests passed!")
            
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
        print("\nMake sure the API server is running with: ./start-lite.sh")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(test_websocket())