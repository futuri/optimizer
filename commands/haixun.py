import http.server
import socketserver
import threading
import os

class MockHTTPRequestHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if hasattr(self.server, 'port') and self.server.port == 3600:
            print("Recibiendo request SOAP en puerto 3600")
            self._handle_soap_request()
        else:
            self._respond_default()
        
    def do_GET(self):
        self._respond_default()
            
    def _handle_soap_request(self):
        print("Maneja requests SOAP en puerto 3600")
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        print(f"SOAP Request recibido:\n{post_data}")  # Debug
        
        # Determinar qué archivo XML retornar
        xml_file = None
        if 'GetAccountData' in post_data:
            xml_file = 'step1.xml'
            print("Detectado: GetAccountData")
        elif 'GetIP' in post_data:
            xml_file = 'step2.xml'
            print("Detectado: GetIP")
        elif 'AccountLogin' in post_data:
            xml_file = 'step3.xml'
            print("Detectado: AccountLogin")
        
        if xml_file and os.path.exists(xml_file):
            self._respond_with_file(xml_file)
        else:
            print(f"No se encontró archivo: {xml_file}")
            self._respond_error()
    
    def _respond_with_file(self, filename):
        """Responde con contenido de archivo XML"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                xml_content = f.read()
            
            self.send_response(200)
            self.send_header('Content-type', 'text/xml; charset=utf-8')
            self.send_header('SOAPAction', '')
            self.end_headers()
            self.wfile.write(xml_content.encode('utf-8'))
            print(f"Respondido con {filename}")
        except Exception as e:
            print(f"Error leyendo {filename}: {e}")
            self._respond_error()
    
    def _respond_error(self):
        """Responde con error SOAP"""
        self.send_response(500)
        self.send_header('Content-type', 'text/xml; charset=utf-8')
        self.end_headers()
        error_xml = '''<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
    <soap:Body>
        <soap:Fault>
            <faultcode>Server</faultcode>
            <faultstring>Request not recognized</faultstring>
        </soap:Fault>
    </soap:Body>
</soap:Envelope>'''
        self.wfile.write(error_xml.encode('utf-8'))
    
    def _respond_default(self):
        """Respuesta por defecto para otros puertos"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        response = f"<html><body><h1>OK (200)</h1><p>Puerto: {getattr(self.server, 'port', 'unknown')}</p></body></html>"
        self.wfile.write(response.encode('utf-8'))
    
    def log_message(self, format, *args):
        return

class CustomTCPServer(socketserver.TCPServer):
    def __init__(self, server_address, RequestHandlerClass, port):
        super().__init__(server_address, RequestHandlerClass)
        self.port = port

def run_server_on_port(port):
    handler = MockHTTPRequestHandler
    socketserver.TCPServer.allow_reuse_address = True
    
    with CustomTCPServer(("", port), handler, port) as httpd:
        print(f"Servidor iniciado en puerto {port}")
        httpd.serve_forever()

if __name__ == "__main__":
    ports = [3600, 8689]
    
    threads = []
    for port in ports:
        thread = threading.Thread(target=run_server_on_port, args=(port,))
        thread.daemon = True
        threads.append(thread)
        thread.start()
        
    print("Servidores iniciados. Puerto 3600: SOAP, Puerto 8689: Default")
    print("Asegúrate de tener step1.xml, step2.xml y step3.xml en el directorio")
    
    try:
        for thread in threads:
            thread.join()
    except KeyboardInterrupt:
        print("\nDeteniendo servidores...")