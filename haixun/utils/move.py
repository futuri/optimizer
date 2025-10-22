import os
import shutil
import time


class FileMovement:
    
    @staticmethod
    def count_all_items_recursive(path):
        """Cuenta recursivamente todos los archivos y carpetas en un directorio"""
        total = 0
        try:
            for root, dirs, files in os.walk(path):
                total += len(dirs) + len(files)
        except:
            pass
        return total
    
    @staticmethod
    def verify_copy_complete(src_path, dst_path):
        """Verifica que la copia esté completa recursivamente"""
        max_attempts = 300  # 30 segundos máximo
        attempts = 0
        
        while attempts < max_attempts:
            try:
                if os.path.isfile(src_path):
                    # Para archivos, verificar existencia y tamaño
                    if not os.path.exists(dst_path):
                        time.sleep(0.1)
                        attempts += 1
                        continue
                    
                    src_size = os.path.getsize(src_path)
                    dst_size = os.path.getsize(dst_path)
                    if src_size == dst_size:
                        return True
                
                elif os.path.isdir(src_path):
                    # Para carpetas, verificar existencia y contenido recursivo
                    if not os.path.exists(dst_path):
                        time.sleep(0.1)
                        attempts += 1
                        continue
                    
                    src_count = FileMovement.count_all_items_recursive(src_path)
                    dst_count = FileMovement.count_all_items_recursive(dst_path)
                    
                    if src_count == dst_count and src_count > 0:
                        # Verificación adicional: comparar estructura
                        try:
                            src_items = set()
                            dst_items = set()
                            
                            for root, dirs, files in os.walk(src_path):
                                for d in dirs:
                                    rel_path = os.path.relpath(os.path.join(root, d), src_path)
                                    src_items.add(('dir', rel_path))
                                for f in files:
                                    rel_path = os.path.relpath(os.path.join(root, f), src_path)
                                    src_items.add(('file', rel_path))
                            
                            for root, dirs, files in os.walk(dst_path):
                                for d in dirs:
                                    rel_path = os.path.relpath(os.path.join(root, d), dst_path)
                                    dst_items.add(('dir', rel_path))
                                for f in files:
                                    rel_path = os.path.relpath(os.path.join(root, f), dst_path)
                                    dst_items.add(('file', rel_path))
                            
                            if src_items == dst_items:
                                return True
                        except:
                            pass
                
                time.sleep(0.1)
                attempts += 1
                
            except Exception as e:
                print(f"Error verificando copia: {str(e)}")
                time.sleep(0.1)
                attempts += 1
        
        return False

    @staticmethod
    def move_from_desktop_to_project(project_id, prefix=""):
        """
        Mueve un elemento por llamada y devuelve una tupla ``(continuar, mensaje)``.

        Args:
            project_id (int): identificador del proyecto de destino.
            prefix (str): prefijo que utiliza la carpeta temporal en el escritorio.

        Returns:
            tuple[bool, str]: ``True`` cuando quedan elementos por mover junto a un
            mensaje descriptivo. Devuelve ``False`` cuando no quedan elementos o la
            carpeta origen ya no existe.
        """
        desktop_folder = fr"C:\Users\SAVEC\Desktop\{prefix}_{project_id}"
        project_folder = fr"C:\core\static\projects\{project_id}\files"

        if not os.path.exists(desktop_folder):
            return False, f"Carpeta temporal no encontrada: {desktop_folder}"

        os.makedirs(project_folder, exist_ok=True)

        try:
            entries = list(os.listdir(desktop_folder))
        except OSError as exc:
            return False, f"Error listando {desktop_folder}: {exc}"

        if not entries:
            try:
                shutil.rmtree(desktop_folder, ignore_errors=True)
            except OSError:
                pass
            return False, "Carpeta temporal vacía"

        entry = entries[0]
        src_path = os.path.join(desktop_folder, entry)
        dst_path = os.path.join(project_folder, entry)

        if not os.path.exists(src_path):
            try:
                remaining = bool(os.listdir(desktop_folder))
            except OSError:
                remaining = False

            if not remaining:
                try:
                    shutil.rmtree(desktop_folder, ignore_errors=True)
                except OSError:
                    pass
                return False, "Carpeta temporal vacía"
            return True, f"Elemento {entry} ya no existe, continuando"

        try:
            if os.path.isdir(src_path):
                shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
            else:
                shutil.copy2(src_path, dst_path)

            while not FileMovement.verify_copy_complete(src_path, dst_path):
                time.sleep(0.2)

            if os.path.isdir(src_path):
                shutil.rmtree(src_path, ignore_errors=True)
            else:
                try:
                    os.remove(src_path)
                except OSError:
                    pass
        except Exception as exc:
            return True, f"Error moviendo {entry}: {exc}"

        try:
            remaining_entries = os.listdir(desktop_folder)
            if not remaining_entries:
                shutil.rmtree(desktop_folder, ignore_errors=True)
                return False, f"Carpeta temporal {prefix}_{project_id} vacía"
        except OSError:
            remaining_entries = []

        if remaining_entries:
            return True, f"Elementos restantes: {len(remaining_entries)}"
        return False, f"Carpeta temporal {prefix}_{project_id} vacía"


    @staticmethod
    def move_bmp_files_to_autostick(project_id):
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

        print(f"Total archivos BMP movidos a AutoStickLabel: {bmp_files_moved}")

    @staticmethod
    def remove_from_desktop_to_project(project_id, prefix=""):
        """Elimina la carpeta temporal del escritorio para un proyecto"""
        desktop_folder = fr"C:\Users\SAVEC\Desktop\{prefix}_{project_id}"

        if os.path.exists(desktop_folder):
            try:
                shutil.rmtree(desktop_folder)
                print(f"✓ Carpeta eliminada: {desktop_folder}")
            except Exception as e:
                print(f"Error eliminando carpeta {desktop_folder}: {str(e)}")
        else:
            print(f"Carpeta no encontrada: {desktop_folder}")
