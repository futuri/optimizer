from celery import shared_task
from pywinauto import Application
from optimization.models.optimization import Optimization as OptimizationModel
import time
import os
from redis import Redis
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from haixun.utils.bdferreteria import BDFerreteriaUtil
from baropt.utils.batch import BatchUtil
from project.tasks.conformity import ConformityTask
import shutil
import ctypes

class BarOpt:

    @shared_task(name="haixun.baropt.optimize", queue="default")
    def optimize(optimization_id, project_id):
        redis = Redis()
        lock = None
        channel_layer = get_channel_layer()
        lock_key = "baropt:focus_lock"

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
            """Busca diálogo de error, extrae mensaje y lanza excepción"""
            attempts = 0
            while attempts < retries:
                try:
                    dlg = win32.window(title=title)
                    dlg.wait('visible', timeout=timeout)
                    if focus(dlg):
                        msg = ""
                        for child in dlg.children():
                            text = child.window_text()
                            if text and len(text) > len(msg):
                                msg = text

                        error_msg = f"Error: {msg or message}"
                        emit_error(error_msg)
                        raise Exception(error_msg)
                    redis.delete(lock_key)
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
                    if focus(dlg):
                        btn_aceptar = dlg.child_window(title="Aceptar")
                        btn_aceptar.click_input()
                    redis.delete(lock_key)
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

        def focus(element, retries=10, lock_timeout=10):
            """Intenta obtener lock y hacer focus en elemento"""
            lock_id = f"{optimization_id}:{time.time()}"
            attempts = 0
            
            while attempts < retries:
                try:
                    # Intentar adquirir el lock
                    acquired = redis.set(lock_key, lock_id, nx=True, ex=lock_timeout)
                    if not acquired:
                        # Otro proceso tiene el lock, esperar
                        time.sleep(1)
                        attempts += 1
                        continue
                    
                    # Tenemos el lock, intentar focus
                    element.set_focus()
                    time.sleep(0.1)
                    
                    foreground = ctypes.windll.user32.GetForegroundWindow()
                    if foreground == element.handle:
                        return True
                    
                except:
                    pass
                
                time.sleep(0.5)
                attempts += 1
            return False

        try:
            if not project_id:
                emit_error("ID del proyecto no proporcionado")
                return None

            optimization = OptimizationModel.objects.filter(id=optimization_id).first()
            if not optimization:
                emit_error("Optimización no encontrada")
                return None

            optimization.mark_started()
            emit_progress(2, "Iniciando optimización...")

            conformity_task_id = f"conformity_{optimization_id}_{project_id}"
            ConformityTask.generate.apply_async(
                args=(optimization_id, project_id),
                task_id=conformity_task_id,
                countdown=86400
            )

            path = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), 'static', 'optimization', str(optimization_id))
            xml = f"{path}\\{project_id}.xml"
            pdf = f"{path}\\{project_id}.pdf"

            #Limpiar informacion anterior si existe
            BatchUtil.check()

            # Drop file pdf
            if os.path.exists(pdf):
                os.remove(pdf)

            #ctypes.windll.user32.SetProcessDPIAware()
            emit_progress(5, "Iniciando BarOpt...")

            baropt_exe = os.path.join(os.environ.get('CORE_PATH', 'C:\\core'), '.bin', 'HaiXun', 'BarOpt.exe')
            win32 = Application(backend="win32").start(baropt_exe)
            uia = Application(backend="uia").connect(process=win32.process)


            ##########
            # ACCION
            ##########
            emit_progress(10, "Esperando a BarOpt...")
            
            # Usar process_id para asegurar que trabajamos con nuestra instancia
            attempts = 0
            while attempts < 5:
                try:
                    dlg_win32 = win32.window(title="HaiXunSoft")
                    dlg_uia = uia.window(title="HaiXunSoft")
                    dlg_win32.wait('visible', timeout=5)
                    dlg_win32.wait('ready', timeout=5)
                    break
                except:
                    time.sleep(0.5)
                attempts += 1
            emit_progress(15, "BarOpt lista.")

            # Seleccionar material
            ##########
            # ACCION
            ##########
            if focus(dlg_win32):
                dlg_win32.type_keys('{TAB}+{F10}{DOWN 3}{ENTER}')
            redis.delete(lock_key)
            emit_progress(20, "Seleccionando material...")

            def choose():
                choose_dlg = win32.window(title_re='choose raw material')
                choose_dlg.wait('ready', timeout=5)
                choose_dlg.wait('visible', timeout=5)
                if focus(choose_dlg):
                    btn_select_all = choose_dlg.child_window(auto_id="btnXSelectAll")
                    btn_select_all.type_keys("{ENTER}")
                    btn_confirm = choose_dlg.child_window(auto_id="btnXConfirm")
                    btn_confirm.type_keys("{ENTER}")
                redis.delete(lock_key)

            retry(choose, retries=3)

            emit_progress(25, "Material seleccionado.")

            # Cargar xml
            ##########
            # ACCION
            ##########
            if focus(dlg_win32):
                tab_control = dlg_win32.child_window(auto_id="tabControlOpt")
                tab_control.select(1)
            redis.delete(lock_key)

            current_tab = tab_control.get_selected_tab()
            dgvPartsMaterial = dlg_uia.child_window(auto_id="dgvPartsMaterial")

            #Selecciono opcion del del menu
            if focus(dlg_win32):
                dlg_win32.type_keys('{TAB}+{F10}{DOWN 11}{ENTER}')
            redis.delete(lock_key)

            emit_progress(30, "Iniciando carga de XML.")

            def select_xml():
                select_xml_dlg = win32.window(title='Please select the order file you want to import.')
                select_xml_dlg.wait('ready', timeout=5)
                select_xml_dlg.wait('visible', timeout=5)
                if focus(select_xml_dlg):
                    select_xml_dlg.type_keys(fr"{xml}{{ENTER}}")
                redis.delete(lock_key)

            retry(select_xml, retries=3)

            # Esperar a que se cargue el contenido con un timeout seguro
            try:
                dgvPartsMaterial.wait('visible', timeout=30)
                # Pequeña pausa para asegurar que se renderice el contenido
                time.sleep(1)
            except:
                emit_progress(40, "Advertencia: Timeout esperando. No se pudo determinar que la lista esta llena")

            emit_progress(40, "Archivo XML cargado.")

            check_error(title='Exception', message="Existe un error en los indices.", timeout=1, retries=3)

            # Envio a optimizar
            ##########
            # ACCION
            ##########
            emit_progress(45, "Enviando orden de optimización...")
            if focus(dlg_win32):
                dlg_win32.type_keys('%c')
                dlg_win32.type_keys('c')
            redis.delete(lock_key)
            emit_progress(50, "Optimizando...")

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
                    emit_progress(min(50 + (elapsed / 240 * 15), 65), f"Optimizando ({int(elapsed)}s)...")
                    time.sleep(0.5)
                attempts += 1

            if attempts >= 360:
                print(f"[DEBUG] TIMEOUT - Barra no se cerró después de {attempts * 0.5}s")
                raise Exception("Timeout en optimización (>3 minutos)")
            """

            check_dialog(title='tip', percent=65, message="Verificando mensaje de optimización", retries=3)

            while tab_control.get_selected_tab() == current_tab:
                time.sleep(0.5)

            emit_progress(70, "Optimización completada.")

            # VERIFICO SI HAY ERROR
            check_error(title='System hints', message="Un corte especial es incorrecto en alguna de las piezas.", timeout=1, retries=3)


            ##########
            # ACCION
            ##########
            """
            emit_progress(73, "Enviando orden de generación de PDF...")
            if focus(dlg_win32):
                dlg_win32.type_keys('%p')
                dlg_win32.type_keys('I')
            redis.delete(lock_key)#printLayout diagram #打印排版图

            emit_progress(75, "Generando diagrama PDF.")

            def printer():
                printer_dlg = win32.window(title="Imprimir")
                printer_dlg.wait('ready', timeout=5)
                printer_dlg.wait('visible', timeout=5)
                if focus(printer_dlg):
                    printer_dlg.type_keys('{ENTER}')
                redis.delete(lock_key)

            retry(printer, retries=3)

            emit_progress(80, "Guardando diagrama PDF...")

            def save():
                save_dlg = win32.window(title="Guardar impresión como")
                save_dlg.wait('ready', timeout=5)
                save_dlg.wait('visible', timeout=5)
                if focus(save_dlg):
                    save_dlg.type_keys(fr"{pdf}{{ENTER}}")
                redis.delete(lock_key)
            retry(save, retries=3)

            # VERIFICO SI HAY ERROR
            check_error(title='System hints', message="Las coordenadas son incorrectas en alguna de las piezas", retries=5)

            emit_progress(85, "Diagrama PDF guardado.")
            """

            ##########
            # ACCION
            ##########
            emit_progress(88, "Enviando orden de guardado de optimización...")
            if focus(dlg_win32):
                dlg_win32.type_keys('%f')
                dlg_win32.type_keys('s')
            redis.delete(lock_key)

            emit_progress(90, "Guardando optimización.")

            def save_optimized():
                save_optimized_dlg = win32.window(auto_id="FrmSaveBatch")
                save_optimized_dlg.wait('ready', timeout=30)
                save_optimized_dlg.wait('visible', timeout=30)
                if focus(save_optimized_dlg):
                    txt_batch = save_optimized_dlg.child_window(auto_id="txtBatchRemark")
                    txt_batch.type_keys(fr"OPT{optimization_id}{{ENTER}}")
                    btn_confirm = save_optimized_dlg.child_window(auto_id="btnXConfirm")
                    btn_confirm.wait('visible', timeout=5)
                    btn_confirm.click_input()
                redis.delete(lock_key)

            retry(save_optimized, retries=3)

            check_dialog(title='Tips', percent=92, message="Esperando confirmación de guardado...")

            emit_progress(92, "Optimización guardada.")

            ##########
            # ACCION
            ##########
            emit_progress(95, "Generando pedido...")
            pedido = BDFerreteriaUtil.pedido(project_id=project_id, optimization=optimization)
            if pedido.get("status") == "success":
                optimization.mark_finished(order=pedido.get("id"))
                ConformityTask.generate.apply_async(
                    args=(optimization.id, project_id),
                    task_id=f"conformity_{optimization.id}_{project_id}"
                )
                emit_progress(98, "Pedido generado exitosamente.")
            else:
                optimization.mark_failed(notes=pedido.get("message"))
                emit_error(f"Error generando pedido: {pedido.get('message', 'Error desconocido')}")


            ##########
            emit_progress(100, "Optimización completada exitosamente.")

        except Exception as e:
            print(f"-> Error: {e or '(desconocido)'}")
            optimization.mark_failed(notes=str(e))
            emit_error(f"Error: {str(e)}")
        finally:
            try:
                win32.kill()
            except:
                pass