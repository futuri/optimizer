from django.urls import path

from .views.diagram import DiagramView
from .views.pdf import PdfView, ViewerView

urlpatterns = [
    #path('document/diagram/<str:id>', DiagramView.as_view(), name='diagram'),
    #path('document/viewer.html', ViewerView.as_view(), name='viewer'),
    #path('document/pdf/<str:id>.pdf', PdfView.as_view(), name='download'),
]
