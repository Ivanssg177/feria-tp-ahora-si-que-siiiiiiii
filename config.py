import os
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env si existe
load_dotenv()

class Config:
    """Configuración base de la aplicación Flask."""
    # Clave secreta para firmar las sesiones criptográficamente
    SECRET_KEY = os.environ.get('SECRET_KEY', 'una_clave_secreta_por_defecto_muy_segura_12345')
    
    # Configuración de la Base de Datos MySQL
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'auth_system')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    
    # Duración de la sesión (ej. 30 minutos)
    PERMANENT_SESSION_LIFETIME = 1800 
