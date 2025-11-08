import json
from channels.generic.websocket import AsyncWebsocketConsumer

class TrackingConsumer(AsyncWebsocketConsumer):
    
    group_name = "tracking_group"

    async def connect(self):
        """
        (1) เมื่อ Browser (Frontend) พยายามเชื่อมต่อ
        """
        print(f"WebSocket Connect: Trying to join group {self.group_name}")
        
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()
        
        print(f"WebSocket Connect: Client joined group {self.group_name}")

    async def disconnect(self, close_code):
        """
        (2) เมื่อ Browser (Frontend) "ปิด"
        """
        print(f"WebSocket Disconnect (Code: {close_code})")

        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def tracking_update(self, event):
        """
        (3) "ฟังก์ชันนี้" (tracking_update) จะถูก "เรียก" (Call)
            โดย 'signals.py' (ผ่าน 'type': 'tracking.update')
            
            "event" (ข้อมูล) ที่ signals.py ส่งมา...
            ...จะถูกส่ง "ต่อ" (Forward) ไปยัง Browser (Frontend)
        """
        
        message_data = event['message']
        
        print(f"Consumer (tracking_update): Relaying message to browser: {message_data['license_plate']}")

        await self.send(text_data=json.dumps({
            'message': message_data
        }))