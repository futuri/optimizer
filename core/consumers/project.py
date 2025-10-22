import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ProjectConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.project_id = self.scope["url_route"]["kwargs"]["project_id"]
        self.group_name = f"project_{self.project_id}"
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def project_progress(self, event):
        percentage = event["percentage"]
        message = event.get("message", "")
        data = {
            "percentage": percentage,
            "message": message
        }
        await self.send(text_data=json.dumps(data))

    async def project_error(self, event):
        message = event.get("message", "Error en el proceso de optimización")
        data = {
            "error": True,
            "message": message
        }
        await self.send(text_data=json.dumps(data))
        #import asyncio
        #await asyncio.sleep(5)
        await self.close()