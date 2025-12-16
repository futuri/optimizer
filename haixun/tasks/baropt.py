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

        ctypes.windll.user32.SetProcessDPIAware()
        emit_progress(1, "Iniciando BarOpt...")

        baropt_exe = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), '.bin', 'HaiXun', 'BarOpt.exe')
        win32 = Application(backend="win32").start(baropt_exe)
        uia = Application(backend="uia").connect(process=win32.process)

        try:

            with redis.lock("LOCK", blocking=True, timeout=120):
                emit_progress(3, "Esperando a BarOpt...")
                dlg_win32 = win32.window(title="HaiXunSoft")
                dlg_uia = uia.window(title="HaiXunSoft")
                dlg_win32.wait('visible', timeout=5)
                dlg_win32.wait('ready', timeout=5)
                emit_progress(5, "BarOpt lista.")

            # Seleccionar material
            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32.set_focus()
                dlg_win32.type_keys('{TAB}+{F10}{DOWN 3}{ENTER}')
                emit_progress(7, "Seleccionando material...")
                choose_dlg = win32.window(title_re='choose raw material')
                choose_dlg.wait('ready', timeout=30)
                choose_dlg.wait('visible', timeout=30)
                choose_dlg.set_focus()
                choose_dlg.child_window(auto_id="btnXSelectAll").type_keys("{ENTER}")
                choose_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")
                emit_progress(9, "Material seleccionado.")

            # Cargar xml
            with redis.lock("LOCK", blocking=True, timeout=120):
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

                select_xml_dlg = win32.window(title='Please select the order file you want to import.')
                select_xml_dlg.wait('ready', timeout=30)
                select_xml_dlg.wait('visible', timeout=30)
                select_xml_dlg.set_focus()
                select_xml_dlg.type_keys(fr"{xml}{{ENTER}}")

                # Esperar a que se cargue el contenido con un timeout seguro
                try:
                    dgvPartsMaterial.wait('visible', timeout=30)
                    # Pequeña pausa para asegurar que se renderice el contenido
                    time.sleep(1)
                except:
                    emit_progress(13, "Advertencia: Timeout esperando. No se pudo determinar que la lista esta llena")

                emit_progress(13, "Archivo XML cargado.")

            # Envio a optimizar
            with redis.lock("LOCK", blocking=True, timeout=420):
                time.sleep(0.5)
                emit_progress(15, "Enviando orden de optimización...")
                dlg_win32.set_focus()
                dlg_win32.type_keys('%c')
                dlg_win32.type_keys('c')
                emit_progress(17, "Optimizando...")

                #optProgress_dlg = win32.window(auto_id="OptProgress")
                optProgress_dlg = win32.window(title_re='under optimizationcalculate……')
                optProgress_dlg.wait('visible', timeout=180)
                optProgress_dlg.wait_not('visible', timeout=240)
                emit_progress(19, "Optimización completada.")

                while tab_control.get_selected_tab() == current_tab:
                    time.sleep(0.5)

                emit_progress(21, "Cambiando a pestaña de resultados.")

            with redis.lock("LOCK", blocking=True, timeout=120):
                emit_progress(23, "Enviando orden de generación de PDF...")
                dlg_win32.set_focus()
                dlg_win32.type_keys('%p')
                dlg_win32.type_keys('I')#printLayout diagram #打印排版图

                emit_progress(25, "Generando diagrama PDF.")

                printer_dlg = win32.window(title="Imprimir")
                printer_dlg.wait('ready', timeout=30)
                printer_dlg.wait('visible', timeout=30)
                printer_dlg.set_focus()
                printer_dlg.type_keys('{ENTER}')

                emit_progress(27, "Guardando diagrama PDF...")

                save_dlg = win32.window(title="Guardar impresión como")
                save_dlg.wait('ready', timeout=30)
                save_dlg.wait('visible', timeout=30)
                save_dlg.set_focus()
                save_dlg.type_keys(fr"{pdf}{{ENTER}}")

                # VERIFICO SI HAY ERROR
                error_dlg = None
                attempts = 0
                while error_dlg is None and attempts < 5:
                    try:
                        error_dlg = win32.window(title='System hints')
                        error_dlg.wait('visible', timeout=1)
                        error_dlg.set_focus()
                        
                        # Recorrer todos los elementos internos del diálogo
                        error_message = ""
                        try:
                            # Obtener todos los child windows
                            for child in error_dlg.children():
                                # Ignorar el botón y otros elementos
                                if child.element_info.name != "Aceptar":
                                    text = child.window_text()
                                    # Tomar el texto más largo (que será el mensaje)
                                    if len(text) > len(error_message):
                                        error_message = text
                        except:
                            pass
                        
                        if not error_message:
                            error_message = "Las coordenadas son incorrectas."
                        
                        emit_error(f"Error: {error_message}")
                        win32.kill()
                        break
                    except:
                        time.sleep(0.5)
                    attempts += 1
                # FIN VERIFICO SI HAY ERROR

                emit_progress(29, "Diagrama PDF guardado.")

            with redis.lock("LOCK", blocking=True, timeout=90):
                emit_progress(31, "Enviando orden de guardado de optimización...")
                dlg_win32.set_focus()
                dlg_win32.type_keys('%f')
                dlg_win32.type_keys('s')

                emit_progress(33, "Guardando optimización.")

                save_optimized_dlg = win32.window(auto_id="FrmSaveBatch")
                save_optimized_dlg.wait('ready', timeout=30)
                save_optimized_dlg.wait('visible', timeout=30)
                save_optimized_dlg.set_focus()
                save_optimized_dlg.child_window(auto_id="txtBatchRemark").type_keys(fr"OPT{optimization_id}{{ENTER}}")
                #save_optimized_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")
                save_optimized_dlg.child_window(auto_id="btnXConfirm").click_input()

                success_dlg = None
                attempts = 0
                while success_dlg is None and attempts < 10:
                    try:
                        success_dlg = win32.window(title='Tips')
                        success_dlg.wait('visible', timeout=1)
                        success_dlg.set_focus()
                        success_dlg.child_window(title="Aceptar").click_input()
                        break
                    except:
                        emit_progress(34, "Esperando confirmación de guardado...")
                        time.sleep(0.5)
                    attempts += 1

                emit_progress(35, "Optimización guardada.")

            with redis.lock("LOCK", blocking=True, timeout=60):
                emit_progress(37, "Generando pedido...")
                pedido = BDFerreteriaUtil.pedido(project_id=project_id, optimization=optimization)
                if pedido.get("status") == "success":
                    optimization.mark_finished(order=pedido.get("id"))
                    emit_progress(39, "Pedido generado exitosamente.")
                else:
                    optimization.mark_failed(notes=pedido.get("message"))
                    emit_error(f"Error generando pedido: {pedido.get('message', 'Error desconocido')}")

            with redis.lock("LOCK", blocking=True, timeout=480):
                emit_progress(41, "Enviando orden de generación de GCode...")
                FileMovement.remove_from_desktop_to_project(optimization_id, project_id, "gcode")
                # Detectar toolStripMain
                dlg_uia.set_focus()
                toolstrip = dlg_uia.child_window(auto_id="toolStripMain")
                emit_progress(43, "Generando GCode...")

                # GENERAR GCODE
                tsmiBtnMakeGCode = toolstrip.child_window(title="generate G code")
                tsmiBtnMakeGCode.click_input()

                gcode_button = None
                attempts = 0
                while gcode_button is None  and attempts < 30:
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
                gcode_folder_dlg = win32.window(title="Buscar carpeta")
                gcode_folder_dlg.wait('ready', timeout=30)
                gcode_folder_dlg.wait('visible', timeout=30)
                gcode_folder_dlg.set_focus()
                gcode_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                gcode_folder_dlg.type_keys(fr"gcode_{optimization_id}_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento
                gcode_folder_dlg.child_window(title="Aceptar").click_input()

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(51, "BarOpt escribiendo GCode en disco…")
                    time.sleep(0.5)

                complete_dlg = None
                attempts = 0
                while complete_dlg is None and attempts < 30:
                    try:
                        complete_dlg = win32.window(title='System hints')
                        complete_dlg.wait('visible', timeout=3)
                        complete_dlg.set_focus()
                        complete_dlg.child_window(title="Aceptar").click_input()
                        break
                    except:
                        emit_progress(51, "Esperando confirmación de GCode...")
                        time.sleep(0.5)
                    attempts += 1

                emit_progress(53, "GCode generado.")

            with redis.lock("LOCK", blocking=True, timeout=240):
                FileMovement.remove_from_desktop_to_project(optimization_id, project_id, "label")
                emit_progress(55, "Enviando orden de generación de etiquetas...")
                # GENERAR LABELS
                tsmiBtnMakeBarCode = toolstrip.child_window(title_re="barcode Label")
                tsmiBtnMakeBarCode.click_input()

                emit_progress(57, "Generando etiquetas...")

                frmBarLable_dlg = win32.window(auto_id="FrmBarLable")
                frmBarLable_dlg.wait('ready', timeout=30)
                frmBarLable_dlg.wait('visible', timeout=30)
                frmBarLable_dlg.set_focus()
                frmBarLable_dlg.child_window(auto_id="btnAutoStickLbl").type_keys("{ENTER}")

                emit_progress(59, "Seleccionando carpeta de etiquetas...")

                barcode_folder_dlg = win32.window(title="Buscar carpeta")
                barcode_folder_dlg.wait('ready', timeout=30)
                barcode_folder_dlg.wait('visible', timeout=30)
                barcode_folder_dlg.set_focus()
                barcode_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                barcode_folder_dlg.type_keys(fr"label_{optimization_id}_{project_id}{{ENTER}}")
                time.sleep(0.5)
                barcode_folder_dlg.child_window(title="Aceptar").click_input()
                emit_progress(61, "Esperando generación de etiquetas...")

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(63, "BarOpt escribiendo etiquetas en disco…")
                    time.sleep(0.5)

                export_dlg = None
                attempts = 0
                while export_dlg is None and attempts < 10:
                    try:
                        export_dlg = win32.window(title='Tips')
                        export_dlg.wait('visible', timeout=1)
                        export_dlg.set_focus()
                        export_dlg.child_window(title="Aceptar").click_input()
                        break
                    except:
                        emit_progress(64, "Esperando confirmación de etiquetas...")
                        time.sleep(0.5)
                    attempts += 1

                frmBarLable_dlg.close()

                emit_progress(65, "Etiquetas generadas.")


            with redis.lock("LOCK", blocking=True, timeout=120):
                emit_progress(67, "Enviando orden de generación de DXF...")
                FileMovement.remove_from_desktop_to_project(optimization_id, project_id, "dxf")
                # GENERAR DXF
                tsmiBtnMakeDXF = toolstrip.child_window(title_re="generating DXF")
                tsmiBtnMakeDXF.click_input()
                emit_progress(69, "Generando DXF...")

                dxf_folder_dlg = win32.window(title="Buscar carpeta")
                dxf_folder_dlg.wait('ready', timeout=30)
                dxf_folder_dlg.wait('visible', timeout=30)
                dxf_folder_dlg.set_focus()
                dxf_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                dxf_folder_dlg.type_keys(fr"dxf_{optimization_id}_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento para que se cree la carpeta
                dxf_folder_dlg.child_window(title="Aceptar").click_input()
                emit_progress(71, "Esperando generación de DXF...")

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(73, "BarOpt escribiendo DXF en disco…")
                    time.sleep(0.5)

                complete_dlg = None
                attempts = 0
                while complete_dlg is None and attempts < 10:
                    try:
                        complete_dlg = win32.window(title='System hints')
                        complete_dlg.wait('visible', timeout=1)
                        complete_dlg.set_focus()
                        complete_dlg.child_window(title="Aceptar").click_input()
                        break
                    except:
                        emit_progress(64, "Esperando confirmación final...")
                        time.sleep(0.5)
                    attempts += 1

                emit_progress(75, "Archivos DXF generados.")

            with redis.lock("LOCK", blocking=True, timeout=240):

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
            print(f"-> Error: {e}")
            optimization.mark_failed(notes=str(e))
            emit_error(f"Error: {str(e)}")

        finally:
            win32.kill()