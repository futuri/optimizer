from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.shortcuts import redirect
from sale.models.bdferreteria import Pedido as PedidoModel
from optimization.models.optimization import Optimization as OptimizationModel
from django.conf import settings
from django.http import Http404
from django.views.static import serve
import os
from haixun.utils.edges import EdgesUtil
from django.http import FileResponse
from PIL import ImageGrab
import io

@method_decorator(csrf_exempt, name='dispatch')
class ProjectView(View):
    def get(self, request, id):
        #pedido = PedidoModel.objects.using('ferretero').filter(proyecto=f"#{id}",).first()
        optimization = OptimizationModel.objects.filter(project=id).first()
        #redirect https://savec.pe/cotizacion/pdf/cotizacion-${pedido.id}.pdf
        #return redirect(f"https://savec.pe/cotizacion/pdf/cotizacion-{optimization.order}.pdf")
        #return redirect(f"https://savec.pe/quotation/pdf/{optimization.order}.pdf")

        return redirect(f"http://sistema.savec.pe/pedido/pdfpedido/{optimization.order}")


class ProjectsView(View):
    def get(self, request):
        queryset = OptimizationModel.objects.all().order_by("-created_at")[:20]
        projects = []
        for optimization in queryset:
            projects.append(
                {
                    "project": optimization.project,
                    "id": optimization.id,
                    "name": optimization.name,
                    "started_at": optimization.started_at.isoformat() if optimization.started_at else None,
                    "status": optimization.status,
                    "success": optimization.success,
                    "files": optimization.files if optimization.files is not None else [],
                    "order": optimization.order,
                }
            )
        return JsonResponse(projects, safe=False)

def XMLView(request, id):
    """Vista personalizada para servir PDFs de proyectos"""
    document_root = os.path.join(settings.BASE_DIR, 'static', 'projects')
    
    path = f'{id}/{id}.xml'
    return serve(request, path, document_root=document_root)

def PDFView(request, id):
    """Vista personalizada para servir PDFs de proyectos"""
    document_root = os.path.join(settings.BASE_DIR, 'static', 'projects')
    path = f'{id}/{id}.pdf'
    return serve(request, path, document_root=document_root)


def PDFEdgesView(request, id):
    optimization = OptimizationModel.objects.filter(project=id).first()
    if not optimization:
        raise Http404("Optimization not found")
    
    project_dir = os.path.join(settings.BASE_DIR, 'static', 'projects', optimization.project)
    final_pdf_path = os.path.join(project_dir, f'{optimization.project}_edges.pdf')

    # Verificar si el archivo ya existe
    if not os.path.exists(final_pdf_path):
        # Generar el PDF si no existe
        EdgesUtil.pdf(optimization)
    
    # Servir el archivo PDF
    if os.path.exists(final_pdf_path):
        document_root = os.path.join(settings.BASE_DIR, 'static', 'projects')
        path = f'{optimization.project}/{optimization.project}_edges.pdf'
        return serve(request, path, document_root=document_root)
    else:
        raise Http404("PDF file could not be generated") 


def DXFView(request, id):
    """Vista personalizada para servir archivos DXF de proyectos"""
    document_root = os.path.join(settings.BASE_DIR, 'static', 'projects')
    path = f'{id}/{id}_dxf.zip'
    return serve(request, path, document_root=document_root)

def GCodeView(request, id):
    """Vista personalizada para servir archivos GCode de proyectos"""
    document_root = os.path.join(settings.BASE_DIR, 'static', 'projects')
    path = f'{id}/{id}_gcode.zip'
    return serve(request, path, document_root=document_root)

def ZipView(request, id):
    """Vista personalizada para servir archivos GCode de proyectos"""
    document_root = os.path.join(settings.BASE_DIR, 'static', 'projects')
    path = f'{id}/{id}.zip'
    return serve(request, path, document_root=document_root)

def ScreenshotView(request):
    #pip install pillow
    img = ImageGrab.grab()

    # Convierte a bytes en memoria
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    # Devuelve imagen directa
    return FileResponse(buffer, content_type="image/png")