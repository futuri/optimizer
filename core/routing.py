from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from core.consumers.project import ProjectConsumer
from core.consumers.conformity import ConformityConsumer
from django.urls import path, re_path
from django.core.asgi import get_asgi_application

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": URLRouter([
        re_path(r"ws/project/(?P<project_id>\d+)/$", ProjectConsumer.as_asgi()),
        re_path(r"ws/conformity/(?P<optimization_id>\d+)/(?P<project_id>\d+)/$", ConformityConsumer.as_asgi()),
    ])
})
