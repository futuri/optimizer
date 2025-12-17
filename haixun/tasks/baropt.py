from celery import shared_task
from pywinauto import Application, mouse, keyboard
from pywinauto.findwindows import ElementNotFoundError
from optimization.models.optimization import Optimization as OptimizationModel
import time
import os
import ctypes
from redis import Redis
import threading
import logging
from threading import Thread
from pywinauto import Desktop
import os
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from haixun.utils.bdferreteria import BDFerreteriaUtil
from baropt.utils.batch import BatchUtil
from api.utils import edgebanding
import shutil
from haixun.utils.edges import EdgesUtil
from haixun.utils.move import FileMovement
from haixun.utils.process import ProcessUtil
from haixun.utils.encoding import EncodingUtils

class BarOpt:

    @shared_task(name="haixun.baropt.optimize", queue="default")
    def optimize(optimization_id, project_id):
        redis = Redis()
        channel_layer = get_channel_layer()

        def emit_progress(percentage, message=""):
            async_to_sync(channel_layer.group_send)(
                f"project_{project_id}",
                {
                    "type": "project_progress",
                    "percentage": percentage,
                    "message": message
                }
            )

        def emit_error(message="Error en el proceso de optimización"):
            async_to_sync(channel_layer.group_send)(
                f"project_{project_id}",
                {
                    "type": "project_error",
                    "message": message
                }
            )

        def check_error(title, message="", timeout=1, retries=5):
            """Busca diálogo de error, extrae mensaje y mata proceso (reintenta si no encuentra)"""
            attempts = 0
            while attempts < retries:
                try:
                    dlg = win32.window(title=title)
                    dlg.wait('visible', timeout=timeout)
                    dlg.set_focus()
                    
                    msg = ""
                    for child in dlg.children():
                        text = child.window_text()
                        if text and len(text) > len(msg):
                            msg = text
                    
                    error_msg = f"Error: {msg or message}"
                    emit_error(error_msg)
                    win32.kill()
                    if lock.owned():
                        lock.release()
                except:
                    time.sleep(0.5)

                attempts += 1
                
        def check_dialog(title, percent, message="", retries=10):
            """Busca diálogo, emite progreso y hace clic en botón (reintenta si no encuentra)"""
            attempts = 0
            while attempts < retries:
                try:
                    dlg = win32.window(title=title)
                    dlg.wait('visible', timeout=1)
                    dlg.set_focus()
                    dlg.child_window(title="Aceptar").click_input()
                    break
                except:
                    emit_progress(percent, message)
                    time.sleep(0.5)
                attempts += 1

        def retry(action, retries=3):
            """Ejecuta una acción con reintentos"""
            attempts = 0
            while attempts < retries:
                try:
                    action()
                    break
                except:
                    time.sleep(0.5)
                attempts += 1


        if not project_id:
            emit_error("ID del proyecto no proporcionado")
            return None

        optimization = OptimizationModel.objects.filter(id=optimization_id).first()
        if not optimization:
            emit_error("Optimización no encontrada")
            return None

        optimization.mark_started()
        emit_progress(1, "Iniciando optimización...")

        path = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), 'static', 'optimization', str(optimization_id))
        xml = f"{path}\\{project_id}.xml"
        pdf = f"{path}\\{project_id}.pdf"

        #Limpiar informacion anterior si existe
        BatchUtil.check()

        # Drop file pdf
        if os.path.exists(pdf):
            os.remove(pdf)

        # Drop folder files
        if os.path.exists(f"{path}\\files"):
            shutil.rmtree(f"{path}\\files")

        # Drop zip file
        if os.path.exists(f"{path}\\{project_id}.zip"):
            os.remove(f"{path}\\{project_id}.zip")

        #ctypes.windll.user32.SetProcessDPIAware()
        emit_progress(1, "Iniciando BarOpt...")

        baropt_exe = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), '.bin', 'HaiXun', 'BarOpt.exe')
        win32 = Application(backend="win32").start(baropt_exe)
        uia = Application(backend="uia").connect(process=win32.process)

        try:
            lock = redis.lock("LOCK", blocking=True, timeout=10)
            lock.acquire()

            ##########
            # ACCION
            ##########
            emit_progress(3, "Esperando a BarOpt...")
            
            dlg_win32 = win32.window(title="HaiXunSoft")
            dlg_uia = uia.window(title="HaiXunSoft")
            dlg_win32.wait('visible', timeout=5)
            dlg_win32.wait('ready', timeout=5)

            emit_progress(5, "BarOpt lista.")

            # Seleccionar material
            ##########
            # ACCION
            ##########
            dlg_win32.set_focus()
            dlg_win32.type_keys('{TAB}+{F10}{DOWN 3}{ENTER}')
            emit_progress(7, "Seleccionando material...")

            def choose():
                choose_dlg = win32.window(title_re='choose raw material')
                choose_dlg.wait('ready', timeout=5)
                choose_dlg.wait('visible', timeout=5)
                choose_dlg.set_focus()
                choose_dlg.child_window(auto_id="btnXSelectAll").type_keys("{ENTER}")
                choose_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")

            retry(choose, retries=3)

            emit_progress(9, "Material seleccionado.")

            # Cargar xml
            ##########
            # ACCION
            ##########
            dlg_win32.set_focus()
            tab_control = dlg_win32.child_window(auto_id="tabControlOpt")
            tab_control.set_focus()
            tab_control.select(1)
            current_tab = tab_control.get_selected_tab()
            dgvPartsMaterial = dlg_uia.child_window(auto_id="dgvPartsMaterial")

            #Selecciono opcion del del menu
            dlg_win32.set_focus()
            dlg_win32.type_keys('{TAB}+{F10}{DOWN 11}{ENTER}')

            emit_progress(11, "Iniciando carga de XML.")

            def select_xml():
                select_xml_dlg = win32.window(title='Please select the order file you want to import.')
                select_xml_dlg.wait('ready', timeout=5)
                select_xml_dlg.wait('visible', timeout=5)
                select_xml_dlg.set_focus()
                select_xml_dlg.type_keys(fr"{xml}{{ENTER}}")

            retry(select_xml, retries=3)

            # Esperar a que se cargue el contenido con un timeout seguro
            try:
                dgvPartsMaterial.wait('visible', timeout=30)
                # Pequeña pausa para asegurar que se renderice el contenido
                time.sleep(1)
            except:
                emit_progress(13, "Advertencia: Timeout esperando. No se pudo determinar que la lista esta llena")

            emit_progress(13, "Archivo XML cargado.")

            # Envio a optimizar
            ##########
            # ACCION
            ##########
            emit_progress(15, "Enviando orden de optimización...")
            dlg_win32.set_focus()
            dlg_win32.type_keys('%c')
            dlg_win32.type_keys('c')
            emit_progress(17, "Optimizando...")

            # VERIFICO SI HAY ERROR
            check_error(title='Please check', message="Existe un error en las medidas de las piezas.", timeout=1, retries=3)

            #optProgress_dlg = win32.window(auto_id="OptProgress")

            """
            attempts = 0
            optProgress_dlg = None
            print("[DEBUG] Buscando barra de progreso de optimización...")
            while attempts < 5:
                try:
                    optProgress_dlg = win32.window(title_re='under optimizationcalculate……')
                    optProgress_dlg.wait('visible', timeout=1)
                    print(f"[DEBUG] Barra de progreso encontrada en intento {attempts + 1}")
                    break
                except Exception as e:
                    print(f"[DEBUG] Intento {attempts + 1} fallido: {e}")
                    time.sleep(0.5)
                attempts += 1

                    #dlg.set_focus()
                    #msg = ""
                    #for child in dlg.children():
                    #    text = child.window_text()
                    #    if text and len(text) > len(msg):
                    #        msg = text
                    
            if optProgress_dlg is None:
                print("[DEBUG] Barra de progreso NO encontrada después de 5 intentos")
            else:
                print(f"[DEBUG] optProgress_dlg estado: {optProgress_dlg.is_visible() if optProgress_dlg else 'None'}")

            #4 minutos = 240 segundos
            #240 segundos ÷ 0.5 segundos/iteración = 480 iteraciones
            
            attempts = 0
            while optProgress_dlg is not None and attempts < 360:
                try:
                    optProgress_dlg.wait_not('visible', timeout=5)
                    print(f"[DEBUG] Barra de progreso cerrada en intento {attempts}")
                    break
                except Exception as e:
                    elapsed = (attempts * 0.5)
                    print(f"[DEBUG] Intento {attempts} - Tiempo: {int(elapsed)}s - Visible: {optProgress_dlg.is_visible() if optProgress_dlg else 'N/A'}")
                    emit_progress(min(18 + (elapsed / 240), 19), f"Optimizando ({int(elapsed)}s)...")
                    time.sleep(0.5)
                attempts += 1
            
            if attempts >= 360:
                print(f"[DEBUG] TIMEOUT - Barra no se cerró después de {attempts * 0.5}s")
                raise Exception("Timeout en optimización (>3 minutos)")
            """

            print("[DEBUG] Optimización finalizó correctamente")

            emit_progress(19, "Optimización completada.")


            while tab_control.get_selected_tab() == current_tab:
                time.sleep(0.5)

            emit_progress(21, "Cambiando a pestaña de resultados.")

            # VERIFICO SI HAY ERROR
            check_error(title='System hints', message="Un corte especial es incorrecto en alguna de las piezas.", timeout=1, retries=3)


            ##########
            # ACCION
            ##########
            emit_progress(23, "Enviando orden de generación de PDF...")
            dlg_win32.set_focus()
            dlg_win32.type_keys('%p')
            dlg_win32.type_keys('I')#printLayout diagram #打印排版图

            emit_progress(25, "Generando diagrama PDF.")

            def printer():
                printer_dlg = win32.window(title="Imprimir")
                printer_dlg.wait('ready', timeout=5)
                printer_dlg.wait('visible', timeout=5)
                printer_dlg.set_focus()
                printer_dlg.type_keys('{ENTER}')

            retry(printer, retries=3)

            emit_progress(27, "Guardando diagrama PDF...")

            def save():
                save_dlg = win32.window(title="Guardar impresión como")
                save_dlg.wait('ready', timeout=5)
                save_dlg.wait('visible', timeout=5)
                save_dlg.set_focus()
                save_dlg.type_keys(fr"{pdf}{{ENTER}}")
            retry(save, retries=3)

            # VERIFICO SI HAY ERROR
            check_error(title='System hints', message="Las coordenadas son incorrectas en alguna de las piezas", retries=5)

            emit_progress(29, "Diagrama PDF guardado.")

            ##########
            # ACCION
            ##########
            emit_progress(31, "Enviando orden de guardado de optimización...")
            dlg_win32.set_focus()
            dlg_win32.type_keys('%f')
            dlg_win32.type_keys('s')

            emit_progress(33, "Guardando optimización.")

            def save_optimized():
                save_optimized_dlg = win32.window(auto_id="FrmSaveBatch")
                save_optimized_dlg.wait('ready', timeout=30)
                save_optimized_dlg.wait('visible', timeout=30)
                save_optimized_dlg.set_focus()
                save_optimized_dlg.child_window(auto_id="txtBatchRemark").type_keys(fr"OPT{optimization_id}{{ENTER}}")
                #save_optimized_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")
                save_optimized_dlg.child_window(auto_id="btnXConfirm").click_input()

            retry(save_optimized, retries=3)

            check_dialog(title='Tips', percent=35, message="Esperando confirmación de guardado...")

            emit_progress(35, "Optimización guardada.")

            ##########
            # ACCION
            ##########
            emit_progress(37, "Generando pedido...")
            pedido = BDFerreteriaUtil.pedido(project_id=project_id, optimization=optimization)
            if pedido.get("status") == "success":
                optimization.mark_finished(order=pedido.get("id"))
                emit_progress(39, "Pedido generado exitosamente.")
            else:
                optimization.mark_failed(notes=pedido.get("message"))
                emit_error(f"Error generando pedido: {pedido.get('message', 'Error desconocido')}")

            ##########
            # ACCION
            ##########
            emit_progress(41, "Enviando orden de generación de GCode...")
            FileMovement.remove_from_desktop_to_project(optimization_id, project_id, "gcode")
            # Detectar toolStripMain
            dlg_uia.set_focus()
            toolstrip = dlg_uia.child_window(auto_id="toolStripMain")
            emit_progress(43, "Generando GCode...")

            # GENERAR GCODE
            tsmiBtnMakeGCode = toolstrip.child_window(title="generate G code")
            tsmiBtnMakeGCode.click_input()

            attempts = 0
            while attempts < 30:
                try:
                    gcode_button = dlg_uia.child_window(title="     Enter")
                    gcode_button.wait('ready', timeout=30)
                    gcode_button.wait('visible', timeout=30)
                    gcode_button.click_input()
                    emit_progress(47, "Guardando archivos GCode...")
                    break
                except:
                    emit_progress(45, "Generando archivos GCode...")
                    time.sleep(0.5)
                attempts += 1

            emit_progress(49, "Seleccionando carpeta GCode...")



            def gcode_folder():
                gcode_folder_dlg = win32.window(title="Buscar carpeta")
                gcode_folder_dlg.wait('ready', timeout=5)
                gcode_folder_dlg.wait('visible', timeout=5)
                gcode_folder_dlg.set_focus()
                gcode_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                gcode_folder_dlg.type_keys(fr"gcode_{optimization_id}_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento
                gcode_folder_dlg.child_window(title="Aceptar").click_input()

            retry(gcode_folder, retries=3)

            while ProcessUtil.writing_disk(win32.process):
                emit_progress(51, "BarOpt escribiendo GCode en disco…")
                time.sleep(0.5)

            check_dialog(title='System hints', percent=51, message="Esperando confirmación de GCode...", retries=30)

            emit_progress(53, "GCode generado.")

            ##########
            # ACCION
            ##########
            FileMovement.remove_from_desktop_to_project(optimization_id, project_id, "label")
            emit_progress(55, "Enviando orden de generación de etiquetas...")
            # GENERAR LABELS
            tsmiBtnMakeBarCode = toolstrip.child_window(title_re="barcode Label")
            tsmiBtnMakeBarCode.click_input()

            emit_progress(57, "Generando etiquetas...")

            #la variable se usa ams adelante
            attempts = 0
            while attempts < 3:
                try:
                    frmBarLable_dlg = win32.window(auto_id="FrmBarLable")
                    frmBarLable_dlg.wait('ready', timeout=5)
                    frmBarLable_dlg.wait('visible', timeout=5)
                    frmBarLable_dlg.set_focus()
                    frmBarLable_dlg.child_window(auto_id="btnAutoStickLbl").type_keys("{ENTER}")
                    break
                except:
                    time.sleep(0.5)
                attempts += 1

            emit_progress(59, "Seleccionando carpeta de etiquetas...")

            def barcode_folder():
                barcode_folder_dlg = win32.window(title="Buscar carpeta")
                barcode_folder_dlg.wait('ready', timeout=5)
                barcode_folder_dlg.wait('visible', timeout=5)
                barcode_folder_dlg.set_focus()
                barcode_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                barcode_folder_dlg.type_keys(fr"label_{optimization_id}_{project_id}{{ENTER}}")
                time.sleep(0.5)
                barcode_folder_dlg.child_window(title="Aceptar").click_input()

            retry(barcode_folder, retries=3)


            emit_progress(61, "Esperando generación de etiquetas...")

            while ProcessUtil.writing_disk(win32.process):
                emit_progress(63, "BarOpt escribiendo etiquetas en disco…")
                time.sleep(0.5)

            check_dialog(title='Tips', percent=64, message="Esperando confirmación de etiquetas...", retries=5)

            frmBarLable_dlg.close()

            emit_progress(65, "Etiquetas generadas.")


            ##########
            # ACCION
            ##########
            emit_progress(67, "Enviando orden de generación de DXF...")
            FileMovement.remove_from_desktop_to_project(optimization_id, project_id, "dxf")
            # GENERAR DXF
            tsmiBtnMakeDXF = toolstrip.child_window(title_re="generating DXF")
            tsmiBtnMakeDXF.click_input()
            emit_progress(69, "Generando DXF...")

            def dxf_folder():
                dxf_folder_dlg = win32.window(title="Buscar carpeta")
                dxf_folder_dlg.wait('ready', timeout=30)
                dxf_folder_dlg.wait('visible', timeout=30)
                dxf_folder_dlg.set_focus()
                dxf_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                dxf_folder_dlg.type_keys(fr"dxf_{optimization_id}_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento para que se cree la carpeta
                dxf_folder_dlg.child_window(title="Aceptar").click_input()

            retry(dxf_folder, retries=3)

            emit_progress(71, "Esperando generación de DXF...")

            while ProcessUtil.writing_disk(win32.process):
                emit_progress(73, "BarOpt escribiendo DXF en disco…")
                time.sleep(0.5)

            check_dialog(title='System hints', percent=64, message="Esperando confirmación de DXF...", retries=5)

            emit_progress(75, "Archivos DXF generados.")

            ##########
            # ACCION
            ##########
            while True:
                should_continue, message = FileMovement.move_from_desktop_to_project(optimization_id, project_id, "dxf")
                emit_progress(80, message)
                if not should_continue:
                    break
                time.sleep(0.05)

            while True:
                should_continue, message = FileMovement.move_from_desktop_to_project(optimization_id, project_id, "label")
                emit_progress(85, message)
                if not should_continue:
                    break
                time.sleep(0.05)

            while True:
                should_continue, message = FileMovement.move_from_desktop_to_project(optimization_id, project_id, "gcode")
                emit_progress(90, message)
                if not should_continue:
                    break
                time.sleep(0.05)

            ##########

            # Mover archivos BMP
            emit_progress(92, "Moviendo archivos de etiquetas...")
            FileMovement.move_bmp_files_to_autostick(optimization_id, project_id)

            emit_progress(95, "Convirtiendo a UTF-8 archivos .nc...")
            EncodingUtils.encode_to_utf8(f"{path}\\files\\")

            # Comprimir archivos generados
            emit_progress(97, "Comprimiendo archivos generados...")
            shutil.make_archive(f"{path}\\{project_id}", 'zip', f"{path}\\files")

            emit_progress(100, "Optimización completada exitosamente.")

        except Exception as e:
            print(f"-> Error: {e or '(desconocido)'}")
            optimization.mark_failed(notes=str(e))
            emit_error(f"Error: {str(e)}")

        finally:
            win32.kill()
            if lock.owned():
                lock.release()