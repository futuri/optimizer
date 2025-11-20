from celery import shared_task
from pywinauto import Application, mouse, keyboard
from pywinauto.findwindows import ElementNotFoundError
from optimization.models.optimization import Optimization as OptimizationModel
import time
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


    def remove(optimization_id, project_id, prefix=""):
        """
        Elimina archivos desde el escritorio

        Args:
            project_id (int): ID del proyecto
        """
        FileMovement.remove_from_desktop_to_project(optimization_id, project_id, prefix)

    def move_bmp_files(optimization_id, project_id):
        """
        Mueve archivos .bmp desde la carpeta files/ hacia la carpeta AutoStickLabel/

        Args:
            project_id (int): ID del proyecto
        """
        FileMovement.move_bmp_files_to_autostick(optimization_id, project_id)

    def clean_desktop():
        """
        Elimina todas las carpetas del escritorio de Windows sin excepción
        El escritorio debe mantenerse limpio en ambiente controlado
        """
        desktop_path = r"C:\Users\SAVEC\Desktop"

        try:
            if os.path.exists(desktop_path):
                for item in os.listdir(desktop_path):
                    item_path = os.path.join(desktop_path, item)

                    # Solo eliminar carpetas, no archivos
                    if os.path.isdir(item_path):
                        try:
                            shutil.rmtree(item_path)
                            print(f"Eliminada carpeta del escritorio: {item}")
                        except Exception as e:
                            print(f"Error eliminando carpeta {item}: {str(e)}")

                print("Limpieza del escritorio completada")
        except Exception as e:
            print(f"Error durante limpieza del escritorio: {str(e)}")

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

        path = f"C:\\core\\static\\optimization\\{optimization_id}"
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

        win32 = Application(backend="win32").start(r"C:\core\.bin\HaiXun\BarOpt.exe")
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
                emit_progress(29, "Diagrama PDF guardado.")

            with redis.lock("LOCK", blocking=True, timeout=120):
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
                BarOpt.remove(optimization_id, project_id, "gcode")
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
                gcode_folder_dlg.type_keys(fr"gcode_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento
                gcode_folder_dlg.child_window(title="Aceptar").click_input()

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(51, "BarOpt escribiendo GCode en disco…")
                    time.sleep(0.5)

                emit_progress(53, "GCode generado.")

            with redis.lock("LOCK", blocking=True, timeout=240):
                BarOpt.remove(optimization_id, project_id, "label")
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
                barcode_folder_dlg.type_keys(fr"label_{project_id}{{ENTER}}")
                time.sleep(0.5)
                barcode_folder_dlg.child_window(title="Aceptar").click_input()
                emit_progress(61, "Esperando generación de etiquetas...")

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(63, "BarOpt escribiendo etiquetas en disco…")
                    time.sleep(0.5)

                frmBarLable_dlg.close()

                emit_progress(65, "Etiquetas generadas.")


            with redis.lock("LOCK", blocking=True, timeout=120):
                emit_progress(67, "Enviando orden de generación de DXF...")
                BarOpt.remove(optimization_id, project_id, "dxf")
                # GENERAR DXF
                tsmiBtnMakeDXF = toolstrip.child_window(title_re="generating DXF")
                tsmiBtnMakeDXF.click_input()
                emit_progress(69, "Generando DXF...")

                dxf_folder_dlg = win32.window(title="Buscar carpeta")
                dxf_folder_dlg.wait('ready', timeout=30)
                dxf_folder_dlg.wait('visible', timeout=30)
                dxf_folder_dlg.set_focus()
                dxf_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                dxf_folder_dlg.type_keys(fr"dxf_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento para que se cree la carpeta
                dxf_folder_dlg.child_window(title="Aceptar").click_input()
                emit_progress(71, "Esperando generación de DXF...")

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(73, "BarOpt escribiendo DXF en disco…")
                    time.sleep(0.5)

                emit_progress(75, "Archivos DXF generados.")

            with redis.lock("LOCK", blocking=True, timeout=240):

                while True:
                    should_continue, message = FileMovement.move_from_desktop_to_project(project_id, "dxf")
                    emit_progress(80, message)
                    if not should_continue:
                        break
                    time.sleep(0.05)

                while True:
                    should_continue, message = FileMovement.move_from_desktop_to_project(project_id, "label")
                    emit_progress(85, message)
                    if not should_continue:
                        break
                    time.sleep(0.05)

                while True:
                    should_continue, message = FileMovement.move_from_desktop_to_project(project_id, "gcode")
                    emit_progress(90, message)
                    if not should_continue:
                        break
                    time.sleep(0.05)

            # Mover archivos BMP
            emit_progress(92, "Moviendo archivos de etiquetas...")
            BarOpt.move_bmp_files(optimization_id, project_id)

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

            # Limpiar todas las carpetas del escritorio cuando hay error
            #BarOpt.clean_desktop()

        finally:
            win32.kill()