import subprocess
import base64
from django.http import JsonResponse, HttpResponse
from rest_framework.decorators import api_view

@api_view(['POST', 'GET'])
def RebootView(request):
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')
    
    if not auth_header.startswith('Basic '):
        response = HttpResponse('Autenticación requerida', status=401)
        response['WWW-Authenticate'] = 'Basic realm="Reboot"'
        return response
    
    try:
        credentials = base64.b64decode(auth_header[6:]).decode('utf-8')
        username, password = credentials.split(':', 1)
        
        if username != 'heber' or password != 'heber':
            response = HttpResponse('Credenciales incorrectas', status=401)
            response['WWW-Authenticate'] = 'Basic realm="Reboot"'
            return response
    except:
        response = HttpResponse('Error de autenticación', status=401)
        response['WWW-Authenticate'] = 'Basic realm="Reboot"'
        return response
    
    try:
        subprocess.Popen(['shutdown', '/r', '/t', '0'], shell=True)
        return JsonResponse({'status': 'success', 'message': 'Sistema reiniciando'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
