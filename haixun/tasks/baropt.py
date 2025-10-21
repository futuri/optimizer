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
from haixun.utils.bdferreteria import BDFerreteria
from api.utils import edgebanding
import shutil
from haixun.utils.edges import EdgesUtil

class BarOpt:

    def move(project_id, prefix=""):
        """
        Mueve archivos desde el escritorio a la carpeta del proyecto

        Args:
            project_id (int): ID del proyecto
        """
        desktop_folder = fr"C:\Users\SAVEC\Desktop\{prefix}_{project_id}"
        project_folder = fr"C:\core\static\projects\{project_id}\files"

        # Crear carpeta de destino si no existe
        os.makedirs(project_folder, exist_ok=True)

        # Esperar a que se generen los archivos
        time.sleep(2)

        # Mover todo el contenido de la carpeta del escritorio a la carpeta del proyecto
        if os.path.exists(desktop_folder):
            files_to_move = []
            
            # Primero obtener lista de archivos/carpetas
            for item in os.listdir(desktop_folder):
                src_path = os.path.join(desktop_folder, item)
                dst_path = os.path.join(project_folder, item)
                files_to_move.append((src_path, dst_path, item))
            
            # Mover cada archivo/carpeta y verificar que termine
            for src_path, dst_path, item in files_to_move:
                try:
                    if os.path.isdir(src_path):
                        shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
                        # Verificar que la carpeta se copió completamente
                        while not os.path.exists(dst_path):
                            time.sleep(0.1)
                        # Verificar que el contenido se copió
                        src_count = len(os.listdir(src_path)) if os.path.exists(src_path) else 0
                        dst_count = len(os.listdir(dst_path)) if os.path.exists(dst_path) else 0
                        while dst_count < src_count:
                            time.sleep(0.1)
                            dst_count = len(os.listdir(dst_path)) if os.path.exists(dst_path) else 0
                    else:
                        shutil.copy2(src_path, dst_path)
                        # Verificar que el archivo se copió y tiene el mismo tamaño
                        while not os.path.exists(dst_path):
                            time.sleep(0.1)
                        src_size = os.path.getsize(src_path) if os.path.exists(src_path) else 0
                        dst_size = os.path.getsize(dst_path) if os.path.exists(dst_path) else 0
                        while dst_size != src_size:
                            time.sleep(0.1)
                            dst_size = os.path.getsize(dst_path) if os.path.exists(dst_path) else 0
                    
                    print(f"Movido: {item} -> {project_folder}")
                    
                except Exception as e:
                    print(f"Error moviendo {item}: {str(e)}")
                    continue

            # Esperar un poco más para asegurar que todas las operaciones I/O terminen
            time.sleep(1)

            # Eliminar la carpeta temporal del escritorio después de mover todo
            try:
                shutil.rmtree(desktop_folder)
                print(f"Eliminada carpeta temporal: {desktop_folder}")
            except Exception as e:
                print(f"Error eliminando carpeta temporal: {str(e)}")
        else:
            print(f"Carpeta no encontrada: {desktop_folder}")

    def move_bmp_files(project_id):
        """
        Mueve archivos .bmp desde la carpeta files/ hacia la carpeta AutoStickLabel/

        Args:
            project_id (int): ID del proyecto
        """
        project_folder = fr"C:\core\static\projects\{project_id}\files"
        autostick_folder = fr"C:\core\static\projects\{project_id}\files\AutoStickLabel"

        # Crear carpeta AutoStickLabel si no existe
        os.makedirs(autostick_folder, exist_ok=True)

        # Buscar y mover todos los archivos .bmp desde files/ hacia AutoStickLabel/
        bmp_files_moved = 0
        for item in os.listdir(project_folder):
            if item.lower().endswith('.bmp') and os.path.isfile(os.path.join(project_folder, item)):
                src_path = os.path.join(project_folder, item)
                dst_path = os.path.join(autostick_folder, item)

                try:
                    # Obtener tamaño original
                    src_size = os.path.getsize(src_path)
                    
                    # Mover archivo
                    shutil.move(src_path, dst_path)
                    
                    # Verificar que el archivo se movió completamente
                    while not os.path.exists(dst_path):
                        time.sleep(0.1)
                    
                    # Verificar que el tamaño es correcto
                    dst_size = os.path.getsize(dst_path)
                    while dst_size != src_size:
                        time.sleep(0.1)
                        dst_size = os.path.getsize(dst_path) if os.path.exists(dst_path) else 0
                    
                    print(f"Movido archivo BMP: {item} -> AutoStickLabel/")
                    bmp_files_moved += 1
                    
                except Exception as e:
                    print(f"Error moviendo archivo BMP {item}: {str(e)}")
                    continue

        # Esperar un poco para asegurar que todas las operaciones I/O terminen
        time.sleep(0.5)
        print(f"Total archivos BMP movidos a AutoStickLabel: {bmp_files_moved}")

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

        def emit_progress(percentage):
            async_to_sync(channel_layer.group_send)(
                f"project_{project_id}",
                {
                    "type": "project_progress",
                    "percentage": percentage
                }
            )

        def emit_error():
            async_to_sync(channel_layer.group_send)(
                f"project_{project_id}",
                {
                    "type": "project_error"
                }
            )
   
        if not project_id:
            emit_error()
            return None

        optimization = OptimizationModel.objects.filter(id=optimization_id).first()
        if not optimization:
            emit_error()
            return None
        
        optimization.mark_started()
        emit_progress(2)

        ctypes.windll.user32.SetProcessDPIAware()
        path = f"C:\\core\\static\\projects\\{project_id}"
        xml = f"{path}\\{project_id}.xml"
        pdf = f"{path}\\{project_id}.pdf"
        
        #drop file pdf
        if os.path.exists(pdf):
            os.remove(pdf)

        print(f"Archivo: {xml}")
        ctypes.windll.user32.SetProcessDPIAware()
        emit_progress(5)

        win32 = Application(backend="win32").start(r"C:\core\.bin\HaiXun\BarOpt.exe")
        uia = Application(backend="uia").connect(process=win32.process)
        emit_progress(8)
        try:

            with redis.lock("LOCK", blocking=True, timeout=60):
                dlg_win32 = win32.window(title="HaiXunSoft")
                dlg_uia = uia.window(title="HaiXunSoft")
                dlg_win32.wait('visible', timeout=5)
                dlg_win32.wait('ready', timeout=5)
                emit_progress(12)

            # Seleccionar material
            with redis.lock("LOCK", blocking=True, timeout=60):
                dlg_win32.set_focus()
                dlg_win32.type_keys('{TAB}+{F10}{DOWN 3}{ENTER}')
                choose_dlg = win32.window(title_re='choose raw material')
                choose_dlg.wait('ready', timeout=30)
                choose_dlg.wait('visible', timeout=30)
                choose_dlg.set_focus()
                choose_dlg.child_window(auto_id="btnXSelectAll").type_keys("{ENTER}")
                choose_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")
                emit_progress(18)
      
            # Cargar xml
            with redis.lock("LOCK", blocking=True, timeout=60):
                dlg_win32.set_focus()
                tab_control = dlg_win32.child_window(auto_id="tabControlOpt")
                tab_control.set_focus()
                tab_control.select(1)
                current_tab = tab_control.get_selected_tab()
                dgvPartsMaterial = dlg_uia.child_window(auto_id="dgvPartsMaterial")

                #Selecciono opcion del del menu
                dlg_win32.set_focus()
                dlg_win32.type_keys('{TAB}+{F10}{DOWN 11}{ENTER}')

                select_xml_dlg = win32.window(title='Please select the order file you want to import.')
                select_xml_dlg.wait('ready', timeout=30)
                select_xml_dlg.wait('visible', timeout=30)
                select_xml_dlg.set_focus()
                select_xml_dlg.type_keys(fr"{xml}{{ENTER}}")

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

                emit_progress(25)

            # Envio a optimizar
            with redis.lock("LOCK", blocking=True, timeout=420):
                time.sleep(0.5)
                dlg_win32.set_focus()
                dlg_win32.type_keys('%c')
                dlg_win32.type_keys('c')
                emit_progress(35)

                #optProgress_dlg = win32.window(auto_id="OptProgress")
                optProgress_dlg = win32.window(title_re='under optimizationcalculate……')
                optProgress_dlg.wait('visible', timeout=180)
                optProgress_dlg.wait_not('visible', timeout=240)
                emit_progress(50)

                while tab_control.get_selected_tab() == current_tab:
                    time.sleep(0.5)
                emit_progress(55)
 
            with redis.lock("LOCK", blocking=True, timeout=120):
                dlg_win32.set_focus()
                dlg_win32.type_keys('%p')
                dlg_win32.type_keys('I')#printLayout diagram #打印排版图
            
                printer_dlg = win32.window(title="Imprimir")
                printer_dlg.wait('ready', timeout=30)
                printer_dlg.wait('visible', timeout=30)
                printer_dlg.set_focus()
                printer_dlg.type_keys('{ENTER}')

                save_dlg = win32.window(title="Guardar impresión como")
                save_dlg.wait('ready', timeout=30)
                save_dlg.wait('visible', timeout=30)
                save_dlg.set_focus()
                save_dlg.type_keys(fr"{pdf}{{ENTER}}")
                emit_progress(60)

            with redis.lock("LOCK", blocking=True, timeout=60):
                dlg_win32.set_focus()
                dlg_win32.type_keys('%f')
                dlg_win32.type_keys('s')

                save_optimized_dlg = win32.window(auto_id="FrmSaveBatch")
                save_optimized_dlg.wait('ready', timeout=30)
                save_optimized_dlg.wait('visible', timeout=30)
                save_optimized_dlg.set_focus()
                save_optimized_dlg.child_window(auto_id="txtBatchRemark").type_keys(fr"OPT{project_id}{{ENTER}}")
                save_optimized_dlg.child_window(auto_id="btnXConfirm").type_keys("{ENTER}")
                emit_progress(65)

            with redis.lock("LOCK", blocking=True, timeout=60):
                # Detectar toolStripMain
                dlg_uia.set_focus()
                toolstrip = dlg_uia.child_window(auto_id="toolStripMain")
                emit_progress(70)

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
                        break
                    except:
                        time.sleep(0.5)
                    attempts += 1

                gcode_folder_dlg = win32.window(title="Buscar carpeta")
                gcode_folder_dlg.wait('visible', timeout=30)
                gcode_folder_dlg.set_focus()
                gcode_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                gcode_folder_dlg.type_keys(fr"gcode_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento
                gcode_folder_dlg.child_window(title="Aceptar").click_input()

                BarOpt.move(project_id, "gcode")
                emit_progress(80)

            with redis.lock("LOCK", blocking=True, timeout=60):
                # GENERAR LABELS
                tsmiBtnMakeBarCode = toolstrip.child_window(title_re="barcode Label")
                tsmiBtnMakeBarCode.click_input()


                frmBarLable_dlg = win32.window(auto_id="FrmBarLable")
                frmBarLable_dlg.wait('ready', timeout=30)
                frmBarLable_dlg.wait('visible', timeout=30)
                frmBarLable_dlg.set_focus()
                frmBarLable_dlg.child_window(auto_id="btnAutoStickLbl").type_keys("{ENTER}")
                emit_progress(85)

                barcode_folder_dlg = win32.window(title="Buscar carpeta")
                barcode_folder_dlg.wait('visible', timeout=30)
                barcode_folder_dlg.set_focus()
                barcode_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                barcode_folder_dlg.type_keys(fr"label_{project_id}{{ENTER}}")
                barcode_folder_dlg.child_window(title="Aceptar").click_input()

                time.sleep(0.5)
                frmBarLable_dlg.close()

                # Mover archivos generales primero
                BarOpt.move(project_id, "label")

                # Luego mover específicamente los archivos BMP de AutoStickLabel
                BarOpt.move_bmp_files(project_id)

                emit_progress(90)


            with redis.lock("LOCK", blocking=True, timeout=60):
                # GENERAR DXF
                tsmiBtnMakeDXF = toolstrip.child_window(title_re="generating DXF")
                tsmiBtnMakeDXF.click_input()

                dxf_folder_dlg = win32.window(title="Buscar carpeta")
                dxf_folder_dlg.wait('visible', timeout=30)
                dxf_folder_dlg.set_focus()
                dxf_folder_dlg.child_window(title="Crear &nueva carpeta").click_input()
                dxf_folder_dlg.type_keys(fr"dxf_{project_id}{{ENTER}}")
                time.sleep(0.5)  # Esperar un momento para que se cree la carpeta
                dxf_folder_dlg.child_window(title="Aceptar").click_input()

                BarOpt.move(project_id, "dxf")

            emit_progress(95)

            time.sleep(1)
            pedido = BDFerreteria.pedido(project_id=project_id, optimization=optimization)

            #print(f"Pedido: ", pedido)
            #emit_progress(98)

            # Generar PDF de edges
            #EdgesUtil.pdf(optimization=optimization)
            emit_progress(99)

            if pedido.get("status") == "success":
                optimization.mark_finished(order=pedido.get("id"))
                emit_progress(100) 
            else:
                optimization.mark_failed(notes=pedido.get("message"))
                emit_error()

        except Exception as e:
            print(f"-> Error: {e}")
            optimization.mark_failed(notes=str(e))
            emit_error()

            # Limpiar todas las carpetas del escritorio cuando hay error
            #BarOpt.clean_desktop()

        finally:
            win32.kill()