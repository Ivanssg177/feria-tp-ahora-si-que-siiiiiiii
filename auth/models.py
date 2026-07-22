from database import get_db_connection
import mysql.connector

class Usuario:
    def __init__(self, id, nombre, apellido, email, username, password_hash, created_at=None):
        self.id = id
        self.nombre = nombre
        self.apellido = apellido
        self.email = email
        self.username = username
        self.password_hash = password_hash
        self.created_at = created_at

    @staticmethod
    def crear(nombre, apellido, email, username, password_hash):
        """
        Registra un nuevo usuario en la base de datos de manera segura.
        Utiliza consultas parametrizadas para evitar SQL Injection.
        """
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            query = """
                INSERT INTO usuarios (nombre, apellido, email, username, password_hash)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (nombre, apellido, email, username, password_hash))
            connection.commit()
            return cursor.lastrowid
        except mysql.connector.Error as err:
            connection.rollback()
            raise err
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def buscar_por_email(email):
        """Busca un usuario por su correo electrónico."""
        connection = get_db_connection()
        # dictionary=True nos permite obtener los resultados como diccionario dict[columna] = valor
        cursor = connection.cursor(dictionary=True)
        try:
            query = "SELECT * FROM usuarios WHERE email = %s"
            cursor.execute(query, (email,))
            resultado = cursor.fetchone()
            if resultado:
                return Usuario(**resultado)
            return None
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def buscar_por_username(username):
        """Busca un usuario por su nombre de usuario."""
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            query = "SELECT * FROM usuarios WHERE username = %s"
            cursor.execute(query, (username,))
            resultado = cursor.fetchone()
            if resultado:
                return Usuario(**resultado)
            return None
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def buscar_por_username_o_email(username_o_email):
        """
        Busca un usuario por su nombre de usuario o correo electrónico.
        Útil para permitir el login con cualquiera de los dos identificadores.
        """
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            query = "SELECT * FROM usuarios WHERE username = %s OR email = %s"
            cursor.execute(query, (username_o_email, username_o_email))
            resultado = cursor.fetchone()
            if resultado:
                return Usuario(**resultado)
            return None
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def buscar_por_id(user_id):
        """
        Busca un usuario por su ID.
        Se utiliza principalmente para verificar que la sesión activa pertenezca a un usuario real.
        """
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            query = "SELECT * FROM usuarios WHERE id = %s"
            cursor.execute(query, (user_id,))
            resultado = cursor.fetchone()
            if resultado:
                return Usuario(**resultado)
            return None
        finally:
            cursor.close()
            connection.close()


class CodigoQR:
    def __init__(self, id, usuario_id, nombre, contenido, imagen_base64, created_at=None):
        self.id = id
        self.usuario_id = usuario_id
        self.nombre = nombre
        self.contenido = contenido
        self.imagen_base64 = imagen_base64
        self.created_at = created_at

    @staticmethod
    def crear(usuario_id, nombre, contenido, imagen_base64):
        """Guarda un nuevo código QR en la base de datos."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            query = """
                INSERT INTO codigos_qr (usuario_id, nombre, contenido, imagen_base64)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (usuario_id, nombre, contenido, imagen_base64))
            connection.commit()
            return cursor.lastrowid
        except mysql.connector.Error as err:
            connection.rollback()
            raise err
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def buscar_por_usuario(usuario_id):
        """Obtiene todos los códigos QR generados por un usuario ordenados por fecha descendente."""
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            query = "SELECT * FROM codigos_qr WHERE usuario_id = %s ORDER BY created_at DESC"
            cursor.execute(query, (usuario_id,))
            resultados = cursor.fetchall()
            return [CodigoQR(**res) for res in resultados]
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def buscar_por_id(qr_id):
        """Busca un código QR específico por su ID."""
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            query = "SELECT * FROM codigos_qr WHERE id = %s"
            cursor.execute(query, (qr_id,))
            resultado = cursor.fetchone()
            if resultado:
                return CodigoQR(**resultado)
            return None
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def eliminar(qr_id, usuario_id):
        """Elimina un código QR si pertenece al usuario especificado."""
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            query = "DELETE FROM codigos_qr WHERE id = %s AND usuario_id = %s"
            cursor.execute(query, (qr_id, usuario_id))
            connection.commit()
            return cursor.rowcount > 0
        except mysql.connector.Error as err:
            connection.rollback()
            raise err
        finally:
            cursor.close()
            connection.close()

