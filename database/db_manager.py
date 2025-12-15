import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_name="database/viajes.db"):
        self.db_name = db_name
        self.check_database_dir()
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        self.crear_tablas()

    def check_database_dir(self):
        dirname = os.path.dirname(self.db_name)
        if dirname and not os.path.exists(dirname):
            os.makedirs(dirname)

    def crear_tablas(self):
        try:
            # Tabla Usuarios
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                rol TEXT NOT NULL DEFAULT 'cliente'
            )
            """)

            # Tabla Viajes
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS viajes (
                id_viaje INTEGER PRIMARY KEY AUTOINCREMENT,
                destino TEXT NOT NULL,
                fecha TEXT NOT NULL,
                duracion TEXT NOT NULL,
                precio REAL NOT NULL,
                cupos INTEGER NOT NULL
            )
            """)

            # Tabla Reservas
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservas (
                id_reserva INTEGER PRIMARY KEY AUTOINCREMENT,
                id_usuario INTEGER NOT NULL,
                id_viaje INTEGER NOT NULL,
                fecha_reserva TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_usuario) REFERENCES usuarios (id_usuario),
                FOREIGN KEY (id_viaje) REFERENCES viajes (id_viaje)
            )
            """)
            
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error creando tablas: {e}")

    def ejecutar(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return self.cursor
        except sqlite3.Error as e:
            print(f"Error ejecutando query: {e}")
            raise

    def cerrar(self):
        if self.conn:
            self.conn.close()
