import hashlib
import sqlite3
from database.db_manager import DatabaseManager

class UserService:
    def __init__(self):
        self.db = DatabaseManager()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def registrar(self, nombre, email, password, rol="cliente"):
        try:
            password_hash = self.hash_password(password)
            self.db.ejecutar(
                "INSERT INTO usuarios (nombre, email, password_hash, rol) VALUES (?, ?, ?, ?)",
                (nombre, email, password_hash, rol)
            )
            return True, "Registro exitoso."
        except sqlite3.IntegrityError:
            return False, "El correo electrónico ya está registrado."
        except Exception as e:
            return False, f"Error desconocido: {e}"

    def login(self, email, password):
        password_hash = self.hash_password(password)
        cursor = self.db.ejecutar(
            "SELECT * FROM usuarios WHERE email=? AND password_hash=?",
            (email, password_hash)
        )
        return cursor.fetchone()

    def obtener_usuarios(self):
        try:
            cursor = self.db.ejecutar("SELECT id_usuario, nombre, email, rol FROM usuarios")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error obteniendo usuarios: {e}")
            return []

    def cambiar_rol(self, user_id, nuevo_rol):
        try:
            self.db.ejecutar(
                "UPDATE usuarios SET rol = ? WHERE id_usuario = ?",
                (nuevo_rol, user_id)
            )
            return True, "Rol actualizado correctamente."
        except Exception as e:
            return False, f"Error actualizando rol: {e}"

    def contar_usuarios(self):
        try:
            res = self.db.ejecutar("SELECT COUNT(*) FROM usuarios")
            return res.fetchone()[0]
        except Exception:
            return 0
