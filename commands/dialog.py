import ctypes
from ctypes import wintypes
import threading
import time

# Inicializar DLL
user32 = ctypes.WinDLL('user32', use_last_error=True)

# Constantes
WINEVENT_OUTOFCONTEXT = 0x0000
EVENT_OBJECT_CREATE = 0x8000
EVENT_OBJECT_SHOW = 0x8002
OBJID_WINDOW = 0
BM_CLICK = 0x00F5  # Mensaje para hacer clic en un botón

# Lista de textos de botones a buscar
TARGET_BUTTONS = ["Aceptar"] #, "Enter", "     Enter"

# Contador para debugging
clicked_count = 0

# Prototipo de la callback
WinEventProcType = ctypes.WINFUNCTYPE(
    None,
    wintypes.HANDLE,  # hWinEventHook
    wintypes.DWORD,   # event
    wintypes.HWND,    # hwnd
    wintypes.LONG,    # idObject
    wintypes.LONG,    # idChild
    wintypes.DWORD,   # dwEventThread
    wintypes.DWORD    # dwmsEventTime
)

def get_window_title(hwnd):
    """Obtener el título de una ventana"""
    try:
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return ""
        
        buffer = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buffer, length + 1)
        return buffer.value
    except:
        return ""

def click_button(hwnd, button_text):
    """Hacer clic en un botón"""
    global clicked_count
    try:
        # Enviar mensaje de clic al botón
        user32.SendMessageW(hwnd, BM_CLICK, 0, 0)
        clicked_count += 1
        print(f"Botón activado: '{button_text}' (Total: {clicked_count})")
        return True
    except:
        print(f"Error activando botón: '{button_text}'")
        return False

# Función callback para EnumChildWindows
def enum_child_proc(hwnd, lparam):
    # Obtener el texto del control
    text = get_window_title(hwnd)
    
    # Verificar si el texto coincide con alguno de los botones objetivo
    if text and any(btn.lower() == text.lower() for btn in TARGET_BUTTONS):
        print(f"¡Botón encontrado: '{text}'!")
        click_button(hwnd, text)
        return False  # Detener la enumeración después de encontrar y hacer clic
    
    return True  # Continuar la enumeración

# Definir el prototipo para la función de callback EnumChildWindows
EnumChildProc = ctypes.WINFUNCTYPE(
    wintypes.BOOL,
    wintypes.HWND,    # hwnd
    wintypes.LPARAM   # lParam
)

def find_and_click_button(hwnd):
    """Buscar y hacer clic en el botón objetivo dentro de una ventana"""
    try:
        # Crear la callback para enumerar ventanas hijas
        callback = EnumChildProc(enum_child_proc)
        
        # Enumerar todas las ventanas hijas (controles) de la ventana
        user32.EnumChildWindows(hwnd, callback, 0)
    except Exception as e:
        print(f"Error buscando botones: {e}")

def event_handler(hWinEventHook, event, hwnd, idObject, idChild, dwEventThread, dwmsEventTime):
    """Manejador de eventos de ventanas"""
    try:
        # Solo ventanas top-level
        if idObject != OBJID_WINDOW or idChild != 0:
            return
        
        # Verificar que la ventana sea válida
        if not hwnd:
            return
        
        # Obtener el título de la ventana
        window_title = get_window_title(hwnd)
        
        # Excluir ventanas con título "Buscar carpeta"
        if window_title and "Buscar carpeta" in window_title:
            return
        
        # Buscar y hacer clic en el botón objetivo
        find_and_click_button(hwnd)
    
    except Exception as e:
        print(f"Error en handler: {e}")

def start_listener():
    """Iniciar el listener de eventos"""
    print(f"Iniciando servicio...")
    print(f"Botones objetivo: {TARGET_BUTTONS}")
    
    # Crear la callback
    callback = WinEventProcType(event_handler)
    
    # Instalar el hook para CREATE y SHOW
    hook = user32.SetWinEventHook(
        EVENT_OBJECT_CREATE,      # eventMin
        EVENT_OBJECT_SHOW,        # eventMax
        0,                        # hmodWinEventProc
        callback,                 # callback
        0,                        # idProcess (0 = todos)
        0,                        # idThread (0 = todos)
        WINEVENT_OUTOFCONTEXT
    )
    
    if not hook:
        error = ctypes.get_last_error()
        print(f"Error instalando hook: {error}")
        return
    
    print(f"Hook instalado correctamente")
    print(f"Servicio activo. Presiona Ctrl+C para detener.")
    
    # Bucle de mensajes
    try:
        msg = wintypes.MSG()
        while True:
            result = user32.GetMessageW(ctypes.byref(msg), 0, 0, 0)
            if result == 0:  # WM_QUIT
                break
            elif result == -1:  # Error
                print(f"Error en GetMessageW")
                break
            else:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
    except KeyboardInterrupt:
        print(f"\nDeteniendo servicio...")
    finally:
        # Cleanup
        user32.UnhookWinEvent(hook)
        print(f"Servicio detenido. Total botones activados: {clicked_count}")

if __name__ == "__main__":
    # Puedes agregar más textos de botones aquí si es necesario
    # TARGET_BUTTONS.append("Otro texto")
    
    # Iniciar en hilo principal
    start_listener()