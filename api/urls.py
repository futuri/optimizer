from django.urls import include, path, re_path

from .views.optimize import OptimizeView
from .views.xml import XMLView
from .views.project import (
    ProjectView,
    ProjectsView,
    #XMLView,
    #PDFView,
    #PDFEdgesView,
    #ZipView,
    ScreenshotView,
)
from .views.reboot import RebootView

urlpatterns = [
    path('optimize/', OptimizeView.as_view(), name='optimize'),
    path('xml/', XMLView.as_view(), name='xml'),
    path('projects/', ProjectsView.as_view(), name='projects'),
    #re_path(r'^project/(?P<id>\d+)\.xml$', XMLView, name='xml'),
    #re_path(r'^project/(?P<id>\d+)\.pdf$', PDFView, name='pdf'),
    #re_path(r'^project/(?P<id>\d+)_edges\.pdf$', PDFEdgesView, name='edges'),
    #re_path(r'^project/(?P<id>\d+)_dxf\.zip$', DXFView, name='dxf'),
    #re_path(r'^project/(?P<id>\d+)_gcode\.zip$', GCodeView, name='gcode'),
    #re_path(r'^project/(?P<id>\d+)\.zip$', ZipView, name='zip'),
    path('project/<str:id>', ProjectView.as_view(), name='project'),
    path('screenshot/', ScreenshotView, name='screenshot'),
    path('reboot/', RebootView, name='reboot'),
    path('', include('baropt.urls')),

]
