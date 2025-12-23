"""core URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve
from django.views.generic import TemplateView
import os
from project.views.conformity import ConformityPDFView
from project.views.quotation import QuotationPDFView

BASE_DIR = settings.BASE_DIR
STATIC_ROOT_CUSTOM = os.path.join(BASE_DIR, 'static')

urlpatterns = [
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    #path('conformity/<int:id>.pdf', OldConformityPDFView.as_view(), name='conformity_pdf'),#version antigua
    path('quotation/<int:optimization_id>/<int:project_id>.pdf', QuotationPDFView.as_view(), name='quotation_pdf'),
    path('conformity/<int:optimization_id>/<int:project_id>.pdf', ConformityPDFView.as_view(), name='conformity_pdf'),#version antigua
    re_path(r'^static/(?P<path>.*)$', serve, {
        'document_root': STATIC_ROOT_CUSTOM,
        'show_indexes': False,
    }),
]