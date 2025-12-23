import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ConformityConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.optimization_id = self.scope["url_route"]["kwargs"]["optimization_id"]
        self.project_id = self.scope["url_route"]["kwargs"]["project_id"]
        self.group_name = f"conformity_{self.optimization_id}_{self.project_id}"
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

    async def conformity_progress(self, event):
        percentage = event["percentage"]
        message = event.get("message", "")
        data = {
            "percentage": percentage,
            "message": message
        }
        await self.send(text_data=json.dumps(data))

    async def conformity_complete(self, event):
        pdf_path = event.get("pdf_path", "")
        data = {
            "complete": True,
            "pdf_path": pdf_path
        }
        await self.send(text_data=json.dumps(data))

    async def conformity_error(self, event):
        message = event.get("message", "Error al generar PDF")
        data = {
            "error": True,
            "message": message
        }
        await self.send(text_data=json.dumps(data))
