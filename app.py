from flask import Flask
from config import Config
from database import init_pool
from auth import auth_bp
import logging

# Configuración del registro de logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_app():
    """Fábrica de aplicación Flask (Application Factory Pattern)."""
    app = Flask(__name__)
    
    # Cargar configuraciones globales
    app.config.from_object(Config)
    
    # Inicializar el pool de conexiones de base de datos MySQL
    try:
        with app.app_context():
            init_pool()
    except Exception as e:
        logger.error(f"No se pudo iniciar el pool de base de datos en el arranque: {e}")
        logger.warning("La aplicación intentará reconectarse bajo demanda en cada petición.")

    # Registrar el Blueprint de Autenticación
    # Dejamos url_prefix vacío para que las rutas sean directas (ej: /login en lugar de /auth/login)
    app.register_blueprint(auth_bp, url_prefix='')
    
    logger.info("Aplicación Flask inicializada con éxito.")
    return app

app = create_app()

if __name__ == '__main__':
    # Habilitar modo debug si se ejecuta directamente
    # debug=True activa la recarga automática al hacer cambios en el código
    app.run(debug=True)
