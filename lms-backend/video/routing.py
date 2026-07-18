from django.urls import path
from .consumers import StreamConsumer, WebRTCConsumer

websocket_urlpatterns = [
    path('ws/webrtc/<str:room_name>/', WebRTCConsumer.as_asgi()),
    path('ws/stream/<str:room_name>/', StreamConsumer.as_asgi()),
]
