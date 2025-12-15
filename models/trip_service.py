from database.db_manager import DatabaseManager
import sqlite3

class TripService:
    def __init__(self):
        self.db = DatabaseManager()

    def agregar_viaje(self, destino, fecha, duracion, precio, cupos):
        try:
            self.db.ejecutar(
                "INSERT INTO viajes (destino, fecha, duracion, precio, cupos) VALUES (?, ?, ?, ?, ?)",
                (destino, fecha, duracion, precio, cupos)
            )
            return True, "Viaje agregado exitosamente."
        except sqlite3.Error as e:
            return False, f"Error al agregar viaje: {e}"

    def obtener_viajes(self):
        try:
            cursor = self.db.ejecutar("SELECT * FROM viajes")
            return cursor.fetchall()
        except sqlite3.Error:
            return []

    def eliminar_viaje(self, id_viaje):
        try:
            self.db.ejecutar("DELETE FROM viajes WHERE id_viaje=?", (id_viaje,))
            return True, "Viaje eliminado."
        except sqlite3.Error as e:
            return False, f"Error al eliminar: {e}"
            
    def actualizar_viaje(self, id_viaje, destino, fecha, duracion, precio, cupos):
         try:
            self.db.ejecutar(
                "UPDATE viajes SET destino=?, fecha=?, duracion=?, precio=?, cupos=? WHERE id_viaje=?",
                (destino, fecha, duracion, precio, cupos, id_viaje)
            )
            return True, "Viaje actualizado."
         except sqlite3.Error as e:
            return False, f"Error al actualizar: {e}"

    def contar_viajes(self):
        try:
            res = self.db.ejecutar("SELECT COUNT(*) FROM viajes")
            return res.fetchone()[0]
        except Exception:
            return 0
