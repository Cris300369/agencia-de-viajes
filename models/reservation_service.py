from database.db_manager import DatabaseManager
import sqlite3

class ReservationService:
    def __init__(self):
        self.db = DatabaseManager()

    def crear_reserva(self, id_usuario, id_viaje):
        try:
            # Verificar cupos
            cursor = self.db.ejecutar("SELECT cupos FROM viajes WHERE id_viaje=?", (id_viaje,))
            viaje = cursor.fetchone()
            if not viaje or viaje[0] < 1:
                return False, "No hay cupos disponibles."

            # Crear reserva
            self.db.ejecutar(
                "INSERT INTO reservas (id_usuario, id_viaje) VALUES (?, ?)",
                (id_usuario, id_viaje)
            )
            
            # Descontar cupo
            self.db.ejecutar(
                "UPDATE viajes SET cupos = cupos - 1 WHERE id_viaje=?",
                (id_viaje,)
            )
            
            return True, "Reserva realizada con éxito."
        except sqlite3.Error as e:
            return False, f"Error al reservar: {e}"

    def obtener_reservas_usuario(self, id_usuario):
        try:
            cursor = self.db.ejecutar("""
                SELECT r.id_reserva, v.destino, v.fecha, v.precio 
                FROM reservas r
                JOIN viajes v ON r.id_viaje = v.id_viaje
                WHERE r.id_usuario = ?
            """, (id_usuario,))
            return cursor.fetchall()
        except sqlite3.Error:
            return []
    def contar_reservas_totales(self):
        try:
            res = self.db.ejecutar("SELECT COUNT(*) FROM reservas")
            return res.fetchone()[0]
        except Exception:
            return 0

    def cancelar_reserva(self, id_reserva):
        try:
            # Get trip id to restore quota
            cursor = self.db.ejecutar("SELECT id_viaje FROM reservas WHERE id_reserva=?", (id_reserva,))
            res = cursor.fetchone()
            if not res:
                return False, "Reserva no encontrada."
            
            id_viaje = res[0]

            # Delete reservation
            self.db.ejecutar("DELETE FROM reservas WHERE id_reserva=?", (id_reserva,))

            # Restore quota
            self.db.ejecutar("UPDATE viajes SET cupos = cupos + 1 WHERE id_viaje=?", (id_viaje,))
            
            return True, "Reserva cancelada y cupo restaurado."
        except sqlite3.Error as e:
            return False, f"Error al cancelar: {e}"
