from django.urls import include, path, re_path

from .views.quotation import QuotationView
from .views.optimize import OptimizeView
from .views.xml import XMLView
from .views.project import (
    ProjectView,
    ProjectsView,
    #XMLView,
    #PDFView,
    #PDFEdgesView,
    #ZipView,
)
from .views.commands import RebootView, ScreenshotView

urlpatterns = [
    path('optimize/', OptimizeView.as_view(), name='optimize'),
    path('xml/', XMLView.as_view(), name='xml'),
    path('quotation/', QuotationView.as_view(), name='quotation'),
    path('projects/', ProjectsView.as_view(), name='projects'),
    path('project/<str:id>', ProjectView.as_view(), name='project'),
    path('screenshot/', ScreenshotView, name='screenshot'),
    path('reboot/', RebootView, name='reboot'),
    path('', include('baropt.urls')),
]
