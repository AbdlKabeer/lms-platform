# consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer

class VideoCallConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'video_call_group'

        # Join the WebSocket room
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave the WebSocket room
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json.get('type')

        # Send the message to WebSocket group
        if message_type == 'offer' or message_type == 'answer':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'video_message',
                    'message': text_data_json
                }
            )
        elif message_type == 'ice_candidate':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'ice_candidate_message',
                    'candidate': text_data_json['candidate']
                }
            )

    # Receive message from WebSocket group
    async def video_message(self, event):
        message = event['message']
        await self.send(text_data=json.dumps(message))

    async def ice_candidate_message(self, event):
        candidate = event['candidate']
        await self.send(text_data=json.dumps({'type': 'ice_candidate', 'candidate': candidate}))


import json
from channels.generic.websocket import AsyncWebsocketConsumer

class ScreenShareConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Add the user to a group for signaling (e.g., "room_name")
        self.room_name = self.scope['url_route']['kwargs'].get('room_name', 'default')
        self.room_group_name = f'screen_share_{self.room_name}'

        # Join the group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave the group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)

        # Handle incoming data (screen-sharing signaling)
        if data.get('type') == 'offer':
            # Broadcast the offer to other participants
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'forward_offer',
                    'offer': data['offer'],
                    'sender': self.channel_name,
                }
            )
        elif data.get('type') == 'answer':
            # Relay the answer to the original sender
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'forward_answer',
                    'answer': data['answer'],
                    'receiver': self.channel_name,
                }
            )
        elif data.get('type') == 'confirmation':
            # Handle confirmation that the screen is visible
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'screen_sharing_confirmation',
                    'user_id': data['user_id'],
                }
            )

    async def forward_offer(self, event):
        # Send the offer to all participants except the sender
        if event['sender'] != self.channel_name:
            await self.send(text_data=json.dumps({
                'type': 'offer',
                'offer': event['offer'],
            }))

    async def forward_answer(self, event):
        # Relay the answer back to the sender
        if event['receiver'] == self.channel_name:
            await self.send(text_data=json.dumps({
                'type': 'answer',
                'answer': event['answer'],
            }))

    async def screen_sharing_confirmation(self, event):
        # Send confirmation to the screen sharer
        await self.send(text_data=json.dumps({
            'type': 'confirmation',
            'user_id': event['user_id'],
            'message': 'Screen sharing is visible to the user.',
        }))



import json
from channels.generic.websocket import AsyncWebsocketConsumer

class WebRTCConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'webrtc_{self.room_name}'

        # Join the room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave the room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)

        # Relay signaling messages within the room
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'webrtc_message',
                'message': data,
            }
        )

    async def webrtc_message(self, event):
        # Send message to WebSocket client
        await self.send(text_data=json.dumps(event['message']))



import json
from channels.generic.websocket import AsyncWebsocketConsumer

class StreamConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'stream_{self.room_name}'

        # Add the connection to the group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Remove the connection from the group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        print(text_data)
        # Broadcast the message to the group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'stream_message',
                'message': json.loads(text_data),
            }
        )

    async def stream_message(self, event):
        # Send the message to WebSocket clients
        await self.send(text_data=json.dumps(event['message']))
