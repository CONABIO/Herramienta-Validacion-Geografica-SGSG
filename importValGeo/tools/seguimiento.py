# -*- coding: utf-8 -*-
import os
import datetime
import threading

class LoggerValidacion:
    def __init__(self, ruta_logs, nombre_base, nameBd):
        """
        Inicializa el logger
        
        Args:
            ruta_logs (str): Carpeta donde guardar los logs
            nombre_base (str): Prefijo base del archivo de log
            nameBd (str): Nombre de la tabla que se está validando
        """
        self.ruta_logs = ruta_logs
        self.nameBd = nameBd
        
        # Crear carpeta si no existe
        if not os.path.exists(self.ruta_logs):
            os.makedirs(self.ruta_logs)
        
        # Construir nombre base con nameBd si se proporciona
        if nameBd:
            nombre_archivo = nombre_base + "_" + nameBd
        else:
            nombre_archivo = nombre_base
        
        self.timestamp_inicio = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.archivo_log = os.path.join(self.ruta_logs, nombre_archivo + "_" + self.timestamp_inicio + ".log")
        self.archivo_ultimo = os.path.join(self.ruta_logs, nombre_archivo + "_ultimo.log")
        
        self._iniciar_archivo()
        self._lock = threading.Lock()
        
    
    def _iniciar_archivo(self):
        """Crea el archivo de log con cabecera"""
        cabecera = "\n" + "=" * 80 + "\n"
        cabecera += "LOG DE VALIDACION\n"
        cabecera += "Inicio: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n"
        if self.nameBd:
            cabecera += "Tabla: " + self.nameBd + "\n"
        cabecera += "=" * 80 + "\n"
        
        with open(self.archivo_log, 'w', encoding='utf-8') as f:
            f.write(cabecera)
        
        with open(self.archivo_ultimo, 'w', encoding='utf-8') as f:
            f.write(cabecera)
    
    def info(self, mensaje):
        """Escribe un mensaje de información en el log"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        linea = "[" + timestamp + "] " + mensaje + "\n"
        
        try:
            with self._lock:
                with open(self.archivo_log, 'a', encoding='utf-8') as f:
                    f.write(linea)
                    f.flush()
                
                with open(self.archivo_ultimo, 'a', encoding='utf-8') as f:
                    f.write(linea)
                    f.flush()
        except:
            print(linea)
    
    def error(self, mensaje):
        """Escribe un mensaje de error en el log"""
        self.info("ERROR: " + mensaje)
    
    def warning(self, mensaje):
        """Escribe un mensaje de advertencia en el log"""
        self.info("WARNING: " + mensaje)


# Variable global para mantener la instancia del logger
_logger_global = None

def get_logger(ruta_logs="C:/Temp/", nombre_base="validacion", nameBd=""):
    """
    Obtiene o crea una instancia global del logger
    
    Args:
        ruta_logs (str): Carpeta donde guardar los logs
        nombre_base (str): Prefijo base del archivo de log
        nameBd (str): Nombre de la tabla que se está validando
    
    Returns:
        LoggerValidacion: Instancia del logger
    """
    global _logger_global
    
    # Si ya existe un logger, cerrarlo (opcional)
    # y crear uno nuevo con los nuevos parámetros
    _logger_global = LoggerValidacion(ruta_logs, nombre_base, nameBd)
    
    return _logger_global


def cerrar_logger():
    """Cierra el logger actual (opcional)"""
    global _logger_global
    if _logger_global:
        _logger_global.info("=== LOGGER CERRADO ===")
    _logger_global = None