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
from haixun.utils.batch import BatchUtil
from api.utils import edgebanding
import shutil
from haixun.utils.edges import EdgesUtil
from haixun.utils.move import FileMovement
from haixun.utils.process import ProcessUtil
from haixun.utils.encoding import EncodingUtils


class BarOpt:

    def remove(project_id, prefix=""):
        """
        Elimina archivos desde el escritorio

        Args:
            project_id (int): ID del proyecto
        """
        FileMovement.remove_from_desktop_to_project(project_id, prefix)

    def move_bmp_files(project_id):
        """
        Mueve archivos .bmp desde la carpeta files/ hacia la carpeta AutoStickLabel/

        Args:
            project_id (int): ID del proyecto
        """
        FileMovement.move_bmp_files_to_autostick(project_id)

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
                    "message": message,
                },
            )

        def emit_error(message="Error en el proceso de optimización"):
            async_to_sync(channel_layer.group_send)(
                f"project_{project_id}", {"type": "project_error", "message": message}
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

        path = f"C:\\core\\static\\projects\\{project_id}"
        xml = f"{path}\\{project_id}.xml"
        pdf = f"{path}\\{project_id}.pdf"


        #Limpiar informacion anterior si existe
        BatchUtil.eliminar(project_id)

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
        emit_progress(3, "Iniciando BarOpt...")

        win32 = Application(backend="win32").start(r"C:\core\.bin\HaiXun\BarOpt.exe")
        uia = Application(backend="uia").connect(process=win32.process)
        emit_progress(5, "Conectando con BarOpt...")
        try:

            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32 = win32.window(title="HaiXunSoft")
                dlg_uia = uia.window(title="HaiXunSoft")
                dlg_win32.wait("visible", timeout=5)
                dlg_win32.wait("ready", timeout=5)
                emit_progress(7, "BarOpt lista.")

            # Seleccionar material
            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32.set_focus()
                dlg_win32.type_keys("{TAB}+{F10}{DOWN 3}{ENTER}")
                choose_dlg = win32.window(title_re="choose raw material")
                choose_dlg.wait("ready", timeout=30)
                choose_dlg.wait("visible", timeout=30)
                choose_dlg.set_focus()
                choose_dlg.child_window(auto_id="btnXSelectAll").type_keys("{ENTER}")
                choose_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")
                emit_progress(10, "Material seleccionado.")

            # Cargar xml
            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32.set_focus()
                tab_control = dlg_win32.child_window(auto_id="tabControlOpt")
                tab_control.set_focus()
                tab_control.select(1)
                current_tab = tab_control.get_selected_tab()
                dgvPartsMaterial = dlg_uia.child_window(auto_id="dgvPartsMaterial")

                # Selecciono opcion del del menu
                dlg_win32.set_focus()
                dlg_win32.type_keys("{TAB}+{F10}{DOWN 11}{ENTER}")

                select_xml_dlg = win32.window(
                    title="Please select the order file you want to import."
                )
                select_xml_dlg.wait("ready", timeout=30)
                select_xml_dlg.wait("visible", timeout=30)
                select_xml_dlg.set_focus()
                select_xml_dlg.type_keys(rf"{xml}{{ENTER}}")

                has_content = None
                attempts = 0
                while has_content is None and attempts < 30:
                    try:
                        row_count = dgvPartsMaterial.item_count()
                        print(f"Row count: {row_count}")
                        if row_count > 0:
                            has_content = True
                            break
                    except:
                        time.sleep(0.5)
                    attempts += 1

                emit_progress(15, "Archivo XML cargado.")

            # Envio a optimizar
            with redis.lock("LOCK", blocking=True, timeout=420):
                time.sleep(0.5)
                dlg_win32.set_focus()
                dlg_win32.type_keys("%c")
                dlg_win32.type_keys("c")
                emit_progress(20, "Optimizando...")

                # optProgress_dlg = win32.window(auto_id="OptProgress")
                optProgress_dlg = win32.window(title_re="under optimizationcalculate……")
                optProgress_dlg.wait("visible", timeout=180)
                optProgress_dlg.wait_not("visible", timeout=240)
                emit_progress(35, "Optimización completada.")

                while tab_control.get_selected_tab() == current_tab:
                    time.sleep(0.5)
                emit_progress(40, "Cambiando a pestaña de resultados.")

            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32.set_focus()
                dlg_win32.type_keys("%p")
                dlg_win32.type_keys("I")  # printLayout diagram #打印排版图

                printer_dlg = win32.window(title="Imprimir")
                printer_dlg.wait("ready", timeout=30)
                printer_dlg.wait("visible", timeout=30)
                printer_dlg.set_focus()
                printer_dlg.type_keys("{ENTER}")

                save_dlg = win32.window(title="Guardar impresión como")
                save_dlg.wait("ready", timeout=30)
                save_dlg.wait("visible", timeout=30)
                save_dlg.set_focus()
                save_dlg.type_keys(rf"{pdf}{{ENTER}}")
                emit_progress(45, "Diagrama PDF generado.")

            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32.set_focus()
                dlg_win32.type_keys("%f")
                dlg_win32.type_keys("s")

                save_optimized_dlg = win32.window(auto_id="FrmSaveBatch")
                save_optimized_dlg.wait("ready", timeout=30)
                save_optimized_dlg.wait("visible", timeout=30)
                save_optimized_dlg.set_focus()
                save_optimized_dlg.child_window(auto_id="txtBatchRemark").type_keys(
                    rf"OPT{project_id}{{ENTER}}"
                )
                save_optimized_dlg.child_window(auto_id="btnXConfirm").type_keys(
                    "{ENTER}"
                )
                emit_progress(50, "Optimización guardada.")

            with redis.lock("LOCK", blocking=True, timeout=60):
                emit_progress(53, "Generando pedido...")
                pedido = BDFerreteriaUtil.pedido(
                    project_id=project_id, optimization=optimization
                )
                if pedido.get("status") == "success":
                    optimization.mark_finished(order=pedido.get("id"))
                    emit_progress(55, "Pedido generado exitosamente.")
                else:
                    optimization.mark_failed(notes=pedido.get("message"))
                    emit_error(
                        f"Error generando pedido: {pedido.get('message', 'Error desconocido')}"
                    )

            with redis.lock("LOCK", blocking=True, timeout=480):
                BarOpt.remove(project_id, "gcode")
                # Detectar toolStripMain
                dlg_uia.set_focus()
                toolstrip = dlg_uia.child_window(auto_id="toolStripMain")
                emit_progress(60, "Generando GCode...")

                # GENERAR GCODE
                tsmiBtnMakeGCode = toolstrip.child_window(title="generate G code")
                tsmiBtnMakeGCode.click_input()

                gcode_button = None
                attempts = 0
                while gcode_button is None and attempts < 30:
                    try:
                        gcode_button = dlg_uia.child_window(title="     Enter")
                        gcode_button.wait("ready", timeout=30)
                        gcode_button.wait("visible", timeout=30)
                        gcode_button.click_input()
                        break
                    except:
                        time.sleep(0.5)
                    attempts += 1

                gcode_folder_dlg = win32.window(title="Buscar carpeta")
                gcode_folder_dlg.wait("ready", timeout=30)
                gcode_folder_dlg.wait("visible", timeout=30)
                gcode_folder_dlg.set_focus()
                gcode_folder_dlg.child_window(
                    title="Crear &nueva carpeta"
                ).click_input()
                gcode_folder_dlg.type_keys(rf"gcode_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento
                gcode_folder_dlg.child_window(title="Aceptar").click_input()

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(65, "BarOpt escribiendo GCode en disco…")
                    time.sleep(0.5)

                emit_progress(70, "GCode generado.")

            with redis.lock("LOCK", blocking=True, timeout=240):
                BarOpt.remove(project_id, "label")
                # GENERAR LABELS
                tsmiBtnMakeBarCode = toolstrip.child_window(title_re="barcode Label")
                tsmiBtnMakeBarCode.click_input()
                emit_progress(72, "Generando etiquetas...")

                frmBarLable_dlg = win32.window(auto_id="FrmBarLable")
                frmBarLable_dlg.wait("ready", timeout=30)
                frmBarLable_dlg.wait("visible", timeout=30)
                frmBarLable_dlg.set_focus()
                frmBarLable_dlg.child_window(auto_id="btnAutoStickLbl").type_keys(
                    "{ENTER}"
                )

                barcode_folder_dlg = win32.window(title="Buscar carpeta")
                barcode_folder_dlg.wait("ready", timeout=30)
                barcode_folder_dlg.wait("visible", timeout=30)
                barcode_folder_dlg.set_focus()
                barcode_folder_dlg.child_window(
                    title="Crear &nueva carpeta"
                ).click_input()
                barcode_folder_dlg.type_keys(rf"label_{project_id}{{ENTER}}")
                time.sleep(0.5)
                barcode_folder_dlg.child_window(title="Aceptar").click_input()
                emit_progress(77, "Esperando generación de etiquetas...")

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(78, "BarOpt escribiendo etiquetas en disco…")
                    time.sleep(0.5)

                frmBarLable_dlg.close()

                emit_progress(80, "Etiquetas generadas.")

            with redis.lock("LOCK", blocking=True, timeout=120):
                BarOpt.remove(project_id, "dxf")
                emit_progress(82, "Generando DXF...")
                # GENERAR DXF
                tsmiBtnMakeDXF = toolstrip.child_window(title_re="generating DXF")
                tsmiBtnMakeDXF.click_input()

                dxf_folder_dlg = win32.window(title="Buscar carpeta")
                dxf_folder_dlg.wait("ready", timeout=30)
                dxf_folder_dlg.wait("visible", timeout=30)
                dxf_folder_dlg.set_focus()
                dxf_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                dxf_folder_dlg.type_keys(rf"dxf_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento para que se cree la carpeta
                dxf_folder_dlg.child_window(title="Aceptar").click_input()

                while ProcessUtil.writing_disk(win32.process):
                    emit_progress(85, "BarOpt escribiendo DXF en disco…")
                    time.sleep(0.5)

                emit_progress(90, "Archivos DXF generados.")

            with redis.lock("LOCK", blocking=True, timeout=240):

                while True:
                    should_continue, message = (
                        FileMovement.move_from_desktop_to_project(project_id, "dxf")
                    )
                    emit_progress(94, message)
                    if not should_continue:
                        break
                    time.sleep(0.1)

                while True:
                    should_continue, message = (
                        FileMovement.move_from_desktop_to_project(project_id, "label")
                    )
                    emit_progress(95, message)
                    if not should_continue:
                        break
                    time.sleep(0.1)

                while True:
                    should_continue, message = (
                        FileMovement.move_from_desktop_to_project(project_id, "gcode")
                    )
                    emit_progress(96, message)
                    if not should_continue:
                        break
                    time.sleep(0.1)

            # Mover archivos BMP
            emit_progress(97, "Moviendo archivos de etiquetas...")
            BarOpt.move_bmp_files(project_id)

            emit_progress(98, "Convirtiendo a UTF-8 archivos .nc...")
            EncodingUtils.encode_to_utf8(f"{path}\\files\\")

            # Comprimir archivos generados
            emit_progress(99, "Comprimiendo archivos generados...")
            shutil.make_archive(f"{path}\\{project_id}", "zip", f"{path}\\files")

            emit_progress(100, "Optimización completada exitosamente.")

        except Exception as e:
            print(f"-> Error: {e}")
            optimization.mark_failed(notes=str(e))
            emit_error(f"Error: {str(e)}")

            # Limpiar todas las carpetas del escritorio cuando hay error
            # BarOpt.clean_desktop()

        finally:
            win32.kill()
