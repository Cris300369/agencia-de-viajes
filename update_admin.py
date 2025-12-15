from models.user_service import UserService

service = UserService()
# Get all users
users = service.db.cursor.execute("SELECT id_usuario, nombre, email, rol FROM usuarios").fetchall()
print("Usuarios antes:", users)

# Update all users to admin for simplicity in this dev environment
service.db.ejecutar("UPDATE usuarios SET rol='admin'")
service.db.conn.commit()

users_after = service.db.cursor.execute("SELECT id_usuario, nombre, email, rol FROM usuarios").fetchall()
print("Usuarios despues:", users_after)
