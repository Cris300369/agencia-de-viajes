import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from models.trip_service import TripService
from models.user_service import UserService

class TripFormWindow:
    def __init__(self, parent, service, trip_data=None, on_close_callback=None):
        self.top = ttk.Toplevel(parent)
        self.service = service
        self.trip_data = trip_data 
        self.on_close_callback = on_close_callback
        
        title = "Editar Viaje" if trip_data else "Registrar Nuevo Viaje"
        self.top.title(title)
        self.center_window(450, 500)
        self.setup_ui()

    def center_window(self, width, height):
        screen_width = self.top.winfo_screenwidth()
        screen_height = self.top.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.top.geometry(f"{width}x{height}+{x}+{y}")

    def setup_ui(self):
        container = ttk.Frame(self.top, padding=30)
        container.pack(fill=BOTH, expand=YES)

        # Destino
        ttk.Label(container, text="Destino").pack(fill=X, anchor=W)
        self.destino = ttk.Entry(container)
        self.destino.pack(fill=X, pady=(5, 10))

        # Date
        ttk.Label(container, text="Fecha (YYYY-MM-DD)").pack(fill=X, anchor=W)
        self.fecha = ttk.DateEntry(container, bootstyle="primary") # Widget calendario cool
        self.fecha.pack(fill=X, pady=(5, 10))

        # Duration
        ttk.Label(container, text="Duración").pack(fill=X, anchor=W)
        self.duracion = ttk.Entry(container)
        self.duracion.pack(fill=X, pady=(5, 10))

        # Price
        row = ttk.Frame(container)
        row.pack(fill=X, pady=5)
        
        col1 = ttk.Frame(row)
        col1.pack(side=LEFT, fill=X, expand=YES, padx=(0, 5))
        ttk.Label(col1, text="Precio").pack(anchor=W)
        self.precio = ttk.Entry(col1)
        self.precio.pack(fill=X)

        col2 = ttk.Frame(row)
        col2.pack(side=LEFT, fill=X, expand=YES, padx=(5, 0))
        ttk.Label(col2, text="Cupos").pack(anchor=W)
        self.cupos = ttk.Entry(col2)
        self.cupos.pack(fill=X)

        # Pre-fill
        if self.trip_data:
            self.destino.insert(0, self.trip_data[1])
            self.fecha.entry.insert(0, self.trip_data[2]) # DateEntry has an internal entry
            self.duracion.insert(0, self.trip_data[3])
            self.precio.insert(0, str(self.trip_data[4]))
            self.cupos.insert(0, str(self.trip_data[5]))

        btn_text = "Guardar Cambios" if self.trip_data else "Registrar Viaje"
        ttk.Button(container, text=btn_text, bootstyle="success", command=self.save).pack(fill=X, pady=20)

    def save(self):
        try:
            p = float(self.precio.get())
            c = int(self.cupos.get())
            # DateEntry.entry.get() to get string date
            f = self.fecha.entry.get() 
            
            if self.trip_data:
                id_viaje = self.trip_data[0]
                success, msg = self.service.actualizar_viaje(
                    id_viaje, self.destino.get(), f, self.duracion.get(), p, c
                )
            else:
                success, msg = self.service.agregar_viaje(
                    self.destino.get(), f, self.duracion.get(), p, c
                )
            
            if success:
                messagebox.showinfo("Éxito", msg)
                self.top.destroy()
                if self.on_close_callback:
                    self.on_close_callback()
            else:
                messagebox.showerror("Error", msg)
        except ValueError:
            messagebox.showerror("Error", "Precio y Cupos deben ser números válidos.")

class AdminDashboard(ttk.Frame):
    def __init__(self, parent, user, logout_callback):
        super().__init__(parent, padding=20)
        self.pack(fill=BOTH, expand=YES)
        
        self.user = user 
        self.logout_callback = logout_callback
        parent.title(f"Panel de Administración - {user[1]}") 
        
        self.trip_service = TripService()
        self.user_service = UserService()
        self.setup_ui()

    def setup_ui(self):
        # Header
        header = ttk.Frame(self)
        header.pack(fill=X, pady=(0, 20))
        ttk.Label(header, text="Gestión de Viajes", font=("Helvetica", 24, "bold"), bootstyle="primary").pack(side=LEFT)
        ttk.Button(header, text="Cerrar Sesión", bootstyle="secondary-outline", command=self.logout_callback).pack(side=RIGHT)

        # Stats Cards
        stats_frame = ttk.Frame(self)
        stats_frame.pack(fill=X, pady=(0, 20))
        
        self.create_stat_card(stats_frame, "Total Usuarios", self.user_service.contar_usuarios(), "info", 0)
        self.create_stat_card(stats_frame, "Viajes Activos", self.trip_service.contar_viajes(), "success", 1)
        # Note: Reservation service not injected yet, instantiating locally for stats
        from models.reservation_service import ReservationService
        res_service = ReservationService()
        self.create_stat_card(stats_frame, "Reservas Totales", res_service.contar_reservas_totales(), "warning", 2)

        # Notebook for Tabs
        notebook = ttk.Notebook(self, bootstyle="primary")
        notebook.pack(fill=BOTH, expand=YES)

        # Tab: Viajes
        self.tab_viajes = ttk.Frame(notebook, padding=10)
        notebook.add(self.tab_viajes, text='Viajes')
        self.setup_viajes_tab()

        # Tab: Users
        self.tab_usuarios = ttk.Frame(notebook, padding=10)
        notebook.add(self.tab_usuarios, text='Usuarios')
        self.setup_usuarios_tab()

    def create_stat_card(self, parent, title, value, color, col_index):
        card = ttk.Frame(parent, bootstyle=f"{color}", padding=15)
        card.pack(side=LEFT, fill=BOTH, expand=YES, padx=5 if col_index == 1 else 0)
        
        # Inner styling
        ttk.Label(card, text=str(value), font=("Helvetica", 28, "bold"), bootstyle=f"inverse-{color}").pack(anchor=CENTER)
        ttk.Label(card, text=title.upper(), font=("Helvetica", 10), bootstyle=f"inverse-{color}").pack(anchor=CENTER)

    def setup_viajes_tab(self):
        # Search & Toolbar Container
        tool_container = ttk.Frame(self.tab_viajes)
        tool_container.pack(fill=X, pady=(0, 10))

        # Search Bar
        search_frame = ttk.Frame(tool_container)
        search_frame.pack(side=LEFT, fill=X, expand=YES, padx=(0, 10))
        ttk.Label(search_frame, text="🔍 Buscar:").pack(side=LEFT)
        self.search_var_viajes = ttk.StringVar()
        self.search_var_viajes.trace("w", self.filtrar_viajes)
        ttk.Entry(search_frame, textvariable=self.search_var_viajes).pack(side=LEFT, fill=X, expand=YES, padx=5)

        # Buttons
        ttk.Button(tool_container, text="+ Nuevo", bootstyle="success", command=self.open_new_trip).pack(side=LEFT, padx=2)
        ttk.Button(tool_container, text="✎ Editar", bootstyle="warning", command=self.open_edit_trip).pack(side=LEFT, padx=2)
        ttk.Button(tool_container, text="🗑 Eliminar", bootstyle="danger", command=self.eliminar_viaje).pack(side=LEFT, padx=2)
        ttk.Button(tool_container, text="↻", bootstyle="info-outline", command=self.cargar_viajes).pack(side=RIGHT)

        # Table
        columns = ('ID', 'Destino', 'Fecha', 'Duración', 'Precio', 'Cupos')
        self.tree = ttk.Treeview(self.tab_viajes, columns=columns, show='headings', bootstyle="primary")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        self.tree.pack(fill=BOTH, expand=YES)
        
        scrollbar = ttk.Scrollbar(self.tab_viajes, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        self.all_trips = [] # Cache for filtering
        self.cargar_viajes()

    def setup_usuarios_tab(self):
        # Search & Toolbar
        tool_container = ttk.Frame(self.tab_usuarios)
        tool_container.pack(fill=X, pady=(0, 10))
        
        # Search Bar
        search_frame = ttk.Frame(tool_container)
        search_frame.pack(side=LEFT, fill=X, expand=YES, padx=(0, 10))
        ttk.Label(search_frame, text="🔍 Buscar:").pack(side=LEFT)
        self.search_var_users = ttk.StringVar()
        self.search_var_users.trace("w", self.filtrar_usuarios)
        ttk.Entry(search_frame, textvariable=self.search_var_users).pack(side=LEFT, fill=X, expand=YES, padx=5)

        # Buttons
        ttk.Button(tool_container, text="👑 Admin", bootstyle="warning", command=self.hacer_admin).pack(side=LEFT, padx=2)
        ttk.Button(tool_container, text="⬇ Cliente", bootstyle="secondary", command=self.quitar_admin).pack(side=LEFT, padx=2)
        ttk.Button(tool_container, text="↻", bootstyle="info-outline", command=self.cargar_usuarios).pack(side=RIGHT)

        # Table
        columns = ('ID', 'Nombre', 'Email', 'Rol')
        self.tree_users = ttk.Treeview(self.tab_usuarios, columns=columns, show='headings', bootstyle="info")
        
        for col in columns:
            self.tree_users.heading(col, text=col)
            self.tree_users.column(col, width=150)
            
        self.tree_users.pack(fill=BOTH, expand=YES)
        
        self.all_users = [] # Cache
        self.cargar_usuarios()

    def open_new_trip(self):
        TripFormWindow(self.master, self.trip_service, on_close_callback=self.cargar_viajes)

    def open_edit_trip(self):
        selected = self.tree.selection()
        if not selected:
            from ttkbootstrap.toast import ToastNotification
            ToastNotification(title="Atención", message="Selecciona un viaje para editar", duration=3000, bootstyle="warning").show_toast()
            return
        trip_data = self.tree.item(selected[0])['values'] 
        TripFormWindow(self.master, self.trip_service, trip_data=trip_data, on_close_callback=self.cargar_viajes)

    def eliminar_viaje(self):
        selected = self.tree.selection()
        if not selected:
            return
        id_viaje = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirmar", "¿Eliminar este viaje?"):
            self.trip_service.eliminar_viaje(id_viaje)
            from ttkbootstrap.toast import ToastNotification
            ToastNotification(title="Eliminado", message="Viaje eliminado correctamente", duration=3000, bootstyle="danger").show_toast()
            self.cargar_viajes()

    def cargar_viajes(self):
        self.all_trips = self.trip_service.obtener_viajes() # Refresh cache
        self.filtrar_viajes()

    def filtrar_viajes(self, *args):
        query = self.search_var_viajes.get().lower()
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for viaje in self.all_trips:
            # viaje: (id, destino, fecha, ...)
            destino = str(viaje[1]).lower()
            if query in destino:
                self.tree.insert('', 'end', values=viaje)

    def cargar_usuarios(self):
        self.all_users = self.user_service.obtener_usuarios()
        self.filtrar_usuarios()

    def filtrar_usuarios(self, *args):
        query = self.search_var_users.get().lower()
        for item in self.tree_users.get_children():
            self.tree_users.delete(item)
            
        for user in self.all_users:
            # user: (id, nombre, email, rol)
            nombre = str(user[1]).lower()
            email = str(user[2]).lower()
            if query in nombre or query in email:
                self.tree_users.insert('', 'end', values=user)

    def hacer_admin(self):
        selected = self.tree_users.selection()
        if not selected:
            from ttkbootstrap.toast import ToastNotification
            ToastNotification(title="Atención", message="Selecciona un usuario", duration=3000, bootstyle="warning").show_toast()
            return
        
        user_data = self.tree_users.item(selected[0])['values']
        user_id = user_data[0]
        nombre = user_data[1]
        rol_actual = user_data[3]

        if rol_actual == 'admin':
            return

        if messagebox.askyesno("Confirmar", f"¿Promover a {nombre}?"):
            success, msg = self.user_service.cambiar_rol(user_id, 'admin')
            if success:
                from ttkbootstrap.toast import ToastNotification
                ToastNotification(title="Éxito", message=msg, duration=3000, bootstyle="success").show_toast()
                self.cargar_usuarios()
            else:
                 messagebox.showerror("Error", msg)

    def quitar_admin(self):
        selected = self.tree_users.selection()
        if not selected:
            from ttkbootstrap.toast import ToastNotification
            ToastNotification(title="Atención", message="Selecciona un usuario", duration=3000, bootstyle="warning").show_toast()
            return
        
        user_data = self.tree_users.item(selected[0])['values']
        user_id = user_data[0]
        nombre = user_data[1]
        rol_actual = user_data[3]

        if rol_actual == 'cliente':
            return

        if str(user_id) == str(self.user[0]):
             messagebox.showwarning("Cuidado", "No puedes quitarte el permiso a ti mismo.")
             return

        if messagebox.askyesno("Confirmar", f"¿Degradar a {nombre}?"):
            success, msg = self.user_service.cambiar_rol(user_id, 'cliente')
            if success:
                from ttkbootstrap.toast import ToastNotification
                ToastNotification(title="Éxito", message=msg, duration=3000, bootstyle="success").show_toast()
                self.cargar_usuarios()
            else:
                messagebox.showerror("Error", msg)


