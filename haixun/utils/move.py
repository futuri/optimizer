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
        Copia archivos desde el escritorio a la carpeta del proyecto

        Args:
            project_id (int): ID del proyecto
            prefix (str): Prefijo de la carpeta en el escritorio
        """
        desktop_folder = fr"C:\Users\SAVEC\Desktop\{prefix}_{project_id}"
        project_folder = fr"C:\core\static\projects\{project_id}\files"

        # Crear carpeta de destino si no existe
        os.makedirs(project_folder, exist_ok=True)

        # Esperar a que se generen los archivos
        time.sleep(2)

        # Copiar todo el contenido de la carpeta del escritorio a la carpeta del proyecto
        if os.path.exists(desktop_folder):
            files_to_move = []
            
            # Primero obtener lista de archivos/carpetas
            try:
                for item in os.listdir(desktop_folder):
                    src_path = os.path.join(desktop_folder, item)
                    dst_path = os.path.join(project_folder, item)
                    files_to_move.append((src_path, dst_path, item))
            except Exception as e:
                print(f"Error listando contenido de {desktop_folder}: {str(e)}")
                return
            
            print(f"Encontrados {len(files_to_move)} elementos para copiar")
            
            # Copiar cada archivo/carpeta y verificar que termine
            for src_path, dst_path, item in files_to_move:
                try:
                    print(f"Iniciando copia de: {item}")
                    
                    if os.path.isdir(src_path):
                        # Usar copytree para copiar recursivamente
                        shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
                        print(f"Copiando carpeta: {item}")
                        
                    elif os.path.isfile(src_path):
                        # Copiar archivo individual
                        shutil.copy2(src_path, dst_path)
                        print(f"Copiando archivo: {item}")
                    
                    # Verificar que la copia esté completa
                    if FileMovement.verify_copy_complete(src_path, dst_path):
                        print(f"✓ Verificado: {item} -> {project_folder}")
                    else:
                        print(f"✗ Advertencia: La verificación de {item} falló")
                    
                except Exception as e:
                    print(f"Error copiando {item}: {str(e)}")
                    continue

            # Esperar un poco más para asegurar que todas las operaciones I/O terminen
            print("Esperando finalización de operaciones I/O...")
            time.sleep(2)

            # No eliminar la carpeta temporal del escritorio (solo copiar)
            print(f"✓ Archivos copiados exitosamente. Carpeta original preservada: {desktop_folder}")
        else:
            print(f"Carpeta no encontrada: {desktop_folder}")

    @staticmethod
    def move_bmp_files_to_autostick(project_id):
        """
        Copia archivos .bmp desde la carpeta files/ hacia la carpeta AutoStickLabel/

        Args:
            project_id (int): ID del proyecto
        """
        project_folder = fr"C:\core\static\projects\{project_id}\files"
        autostick_folder = fr"C:\core\static\projects\{project_id}\files\AutoStickLabel"

        # Crear carpeta AutoStickLabel si no existe
        os.makedirs(autostick_folder, exist_ok=True)

        # Buscar y copiar todos los archivos .bmp desde files/ hacia AutoStickLabel/
        bmp_files_moved = 0
        for item in os.listdir(project_folder):
            if item.lower().endswith('.bmp') and os.path.isfile(os.path.join(project_folder, item)):
                src_path = os.path.join(project_folder, item)
                dst_path = os.path.join(autostick_folder, item)

                try:
                    # Obtener tamaño original
                    src_size = os.path.getsize(src_path)
                    
                    # Copiar archivo (no mover, para preservar el original)
                    shutil.copy2(src_path, dst_path)
                    
                    # Verificar que el archivo se copió completamente
                    while not os.path.exists(dst_path):
                        time.sleep(0.1)
                    
                    # Verificar que el tamaño es correcto
                    dst_size = os.path.getsize(dst_path)
                    while dst_size != src_size:
                        time.sleep(0.1)
                        dst_size = os.path.getsize(dst_path) if os.path.exists(dst_path) else 0
                    
                    print(f"Copiado archivo BMP: {item} -> AutoStickLabel/")
                    bmp_files_moved += 1
                    
                except Exception as e:
                    print(f"Error moviendo archivo BMP {item}: {str(e)}")
                    continue

        # Esperar un poco para asegurar que todas las operaciones I/O terminen
        time.sleep(0.5)
        print(f"Total archivos BMP copiados a AutoStickLabel: {bmp_files_moved}")
