from flask import render_template, redirect, url_for, request, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import re

# Importar el Blueprint y el Modelo de Usuario
from . import auth_bp
from .models import Usuario, CodigoQR
from .qr_handler import generar_codigo_qr_base64

def login_required(f):
    """
    Decorador para proteger rutas privadas.
    Si el usuario no está logueado, lo redirige al login.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Acceso denegado. Por favor inicia sesión primero.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/')
def index():
    """Ruta raíz: Redirige según el estado de la sesión."""
    if 'user_id' in session:
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Manejo de registro de nuevos usuarios."""
    if 'user_id' in session:
        return redirect(url_for('auth.dashboard'))
        
    if request.method == 'POST':
        # Captura de datos del formulario
        nombre = request.form.get('nombre', '').strip()
        apellido = request.form.get('apellido', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # --- VALIDACIONES DE BACKEND ---
        # 1. Validar campos vacíos
        if not all([nombre, apellido, email, username, password, confirm_password]):
            flash('Todos los campos son obligatorios.', 'error')
            return render_template('register.html')

        # 2. Validar formato de correo electrónico
        email_regex = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
        if not re.match(email_regex, email):
            flash('Por favor ingresa un correo electrónico válido.', 'error')
            return render_template('register.html')

        # 3. Validar longitud de la contraseña
        if len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return render_template('register.html')

        # 4. Validar coincidencia de contraseñas
        if password != confirm_password:
            flash('Las contraseñas no coinciden.', 'error')
            return render_template('register.html')

        try:
            # 5. Validar unicidad del correo electrónico
            if Usuario.buscar_por_email(email) is not None:
                flash('El correo electrónico ya está registrado.', 'error')
                return render_template('register.html')

            # 6. Validar unicidad del nombre de usuario
            if Usuario.buscar_por_username(username) is not None:
                flash('El nombre de usuario ya está en uso.', 'error')
                return render_template('register.html')

            # 7. Hashear la contraseña de forma segura
            password_hash = generate_password_hash(password)

            # 8. Guardar en base de datos
            Usuario.crear(nombre, apellido, email, username, password_hash)
            
            flash('¡Registro completado con éxito! Ahora puedes iniciar sesión.', 'success')
            return redirect(url_for('auth.login'))

        except Exception as e:
            flash('Ocurrió un error inesperado al procesar el registro.', 'error')
            # Es buena práctica loguear el error real en backend para depuración
            print(f"Error de base de datos en registro: {e}")
            return render_template('register.html')

    # Si es petición GET, renderiza el formulario vacío
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Manejo de inicio de sesión de usuarios."""
    if 'user_id' in session:
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')

        # Validaciones básicas de backend
        if not username_or_email or not password:
            flash('Por favor ingresa tus credenciales completas.', 'error')
            return render_template('login.html')

        try:
            # Buscar usuario por nombre de usuario o email
            user = Usuario.buscar_por_username_o_email(username_or_email)

            # Verificar si existe y la contraseña coincide
            if user and check_password_hash(user.password_hash, password):
                # Generar variables de sesión seguras
                session.permanent = True  # La sesión dura el tiempo configurado en Config.PERMANENT_SESSION_LIFETIME
                session['user_id'] = user.id
                session['user_nombre'] = user.nombre
                session['user_apellido'] = user.apellido
                session['user_username'] = user.username
                session['user_email'] = user.email

                flash(f'¡Bienvenido de nuevo, {user.nombre}!', 'success')
                return redirect(url_for('auth.dashboard'))
            else:
                flash('Credenciales incorrectas. Verifica tus datos e intenta nuevamente.', 'error')

        except Exception as e:
            flash('Ocurrió un error al procesar el inicio de sesión.', 'error')
            print(f"Error de base de datos en login: {e}")

    return render_template('login.html')

@auth_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard protegido accesible solo para usuarios autenticados."""
    # Verificamos que el usuario siga existiendo en la base de datos
    # para invalidar sesiones huérfanas si una cuenta es eliminada.
    user = Usuario.buscar_por_id(session['user_id'])
    if not user:
        session.clear()
        flash('Tu usuario ya no se encuentra activo.', 'error')
        return redirect(url_for('auth.login'))
        
    codigos = CodigoQR.buscar_por_usuario(session['user_id'])
    return render_template('dashboard.html', codigos=codigos)

@auth_bp.route('/dashboard/generate-qr', methods=['POST'])
@login_required
def generate_qr():
    """Genera un nuevo código QR y lo guarda en la base de datos."""
    nombre = request.form.get('nombre', '').strip()
    contenido = request.form.get('contenido', '').strip()

    if not nombre or not contenido:
        flash('El nombre y el contenido son obligatorios para generar un QR.', 'error')
        return redirect(url_for('auth.dashboard'))

    try:
        imagen_base64 = generar_codigo_qr_base64(contenido)
        CodigoQR.crear(session['user_id'], nombre, contenido, imagen_base64)
        flash('¡Código QR generado y guardado con éxito!', 'success')
    except Exception as e:
        flash('Ocurrió un error al generar el código QR.', 'error')
        print(f"Error generando código QR: {e}")

    return redirect(url_for('auth.dashboard'))

@auth_bp.route('/dashboard/delete-qr/<int:qr_id>', methods=['POST'])
@login_required
def delete_qr(qr_id):
    """Elimina un código QR del historial del usuario."""
    try:
        eliminado = CodigoQR.eliminar(qr_id, session['user_id'])
        if eliminado:
            flash('Código QR eliminado correctamente.', 'success')
        else:
            flash('No se pudo encontrar o eliminar el código QR.', 'error')
    except Exception as e:
        flash('Ocurrió un error al eliminar el código QR.', 'error')
        print(f"Error eliminando código QR: {e}")

    return redirect(url_for('auth.dashboard'))

@auth_bp.route('/logout')
def logout():
    """Cierra la sesión del usuario destruyendo la cookie de sesión."""
    session.clear()
    flash('Has cerrado sesión correctamente. ¡Hasta pronto!', 'success')
    return redirect(url_for('auth.login'))
