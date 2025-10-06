from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import redirect, render
from django.http import HttpResponse
import requests
import os
import subprocess
import requests
import os
from django.views.decorators.cache import never_cache

@method_decorator(csrf_exempt, name='dispatch')
class PdfView(View):

    @method_decorator(never_cache)
    def get(self, request, id):
        # Primero verificamos si el archivo ya existe en el directorio static
        output_path = os.path.join(os.environ.get('BASE_STATIC_PATH'), 'pdf', f'{id}_.pdf')
        #if os.path.exists(output_path):
        #    return redirect(f'/api/document/viewer.html?file=/static/pdf/{id}_.pdf')

        pdf_response = requests.get(
            f"{os.environ.get('OPTIONLINE_FILES_URL')}planos/{id}_.pdf",
            headers={
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36'
            }
        )

        if pdf_response.status_code == 200:
            with open("/tmp/" + id + "_.pdf", 'wb') as f:
                f.write(pdf_response.content)

            qpdf = subprocess.call([
                '/usr/bin/qpdf',
                '--qdf',
                '--object-streams=disable',
                "/tmp/" + id + "_.pdf",
                "/tmp/" + id + "_code.pdf"
            ])

            with open("/tmp/" + id + "_code.pdf", 'r+b') as f:
                content = f.read()
                content = content.replace(b'OPTIMIZADOR', b'SAVEC AREQUIPA')
                content = content.replace(b'/F4 60 Tf', b'/F5 50 Tf')
                content = content.replace(b'/F1 35 Tf', b'/F3 27 Tf')
                content = content.replace(b'1.00000000 0.00000000 0.00000000 1.00000000 1715 2577 Tm', b'1.00000000 0.00000000 0.00000000 1.00000000 1705 2581 Tm')
                content = content.replace(b'/F4 60 Tf', b'/F5 60 Tf')
                content = content.replace(b'\\(C\\) by Lepton Sistemas', b'www.savec.pe')
                content = content.replace(b'1.00000000 0.00000000 0.00000000 1.00000000 1565 2705 Tm', b'1.00000000 0.00000000 0.00000000 1.00000000 1655 2705 Tm')
                content = content.replace(b'/BaseFont /Courier', b'/BaseFont /Helvetica')
                content = content.replace(b'1.00000000 0.00000000 0.00000000 1.00000000 45 2461 Tm', b'1.00000000 0.00000000 0.00000000 1.00000000 33 2455 Tm')
                content = content.replace(b'1.00000000 0.00000000 0.00000000 1.00000000 35 2562 Tm', b'1.00000000 0.00000000 0.00000000 1.00000000 35 2565 Tm')
                content = content.replace(b'/F4 55 Tf', b'/F5 55 Tf')
                content = content.replace(b'/F1 30 Tf', b'/F2 30 Tf')
                content = content.replace(b'1.00000000 0.00000000 0.00000000 1.00000000 1218 2781 Tm', b'1.00000000 0.00000000 0.00000000 1.00000000 1200 2778 Tm')
                f.write(content)

            docinfo = f'[ /Title (Despiece { id }) /Author <FEFF00530041005600450043002000500065007200FA> /Subject (www.savec.pe) /Producer (SAVEC SISTEMAS) /Creator (SAVEC) /DOCINFO pdfmark'
            gs = subprocess.call([
                '/usr/bin/gs',
                '-sDEVICE=pdfwrite',
                '-dPDFSETTINGS=/prepress',
                '-sPAPERSIZE=a4',
                '-dFIXEDMEDIA',
                '-dPDFFitPage',
                '-dNOPAUSE',
                '-dQUIET',
                '-dBATCH',
                '-sOutputFile=' + output_path,
                '-c',
                docinfo,
                '-f',
                '/tmp/' + id + '_code.pdf'
            ])

            # Limpieza de archivos temporales
            try:
                os.remove("/tmp/" + id + "_.pdf")
                os.remove("/tmp/" + id + "_code.pdf")
            except OSError:
                pass

            if gs == 0:
                return redirect(f'/api/document/viewer.html?file=/static/pdf/{id}_.pdf')
            else:
                return HttpResponse("Error al procesar el archivo: " + str(gs), status=200)

        else:
            return HttpResponse("El archivo no existe o el servidor de LeptonOptimizer esta demorando en generar el PDF, prueba actualizando la pagina.", status=404)

        return HttpResponse("", status=200)

@method_decorator(csrf_exempt, name='dispatch')
class ViewerView(View):

    @method_decorator(never_cache)
    @xframe_options_exempt
    def get(self, request):
        file = request.GET.get('file')
        name = file.split('/')[-1]
        return render(request, 'pages/templates/viewer.html', {'file':file, 'name':name})

