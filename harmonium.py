import asyncio
import websockets
import cv2
import numpy as np
import json

cap = cv2.VideoCapture(0)
prev_frame = None

def get_bellows_value():
    global prev_frame

    ret, frame = cap.read()
    if not ret:
        return 0

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (21, 21), 0)

    if prev_frame is None:
        prev_frame = gray
        return 0

    diff = cv2.absdiff(prev_frame, gray)
    thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]

    motion = np.sum(thresh > 0)

    prev_frame = gray

    bellows = min(100, motion // 8000)

    return int(bellows)

async def handler(websocket):
    print("Web app connected!")

    while True:
        bellows = get_bellows_value()

        data = {
            "angle": bellows
        }

        await websocket.send(json.dumps(data))

        await asyncio.sleep(0.05)

async def main():
    async with websockets.serve(handler, "localhost", 8765):
        print("Camera bridge running on port 8765")
        await asyncio.Future()

asyncio.run(main())