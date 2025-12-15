import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from models.trip_service import TripService
from models.reservation_service import ReservationService

class ClientDashboard(ttk.Frame):
    def __init__(self, parent, user, logout_callback):
        super().__init__(parent)
        self.pack(fill=BOTH, expand=YES)
        
        self.user = user
        self.logout_callback = logout_callback
        parent.title(f"Catálogo de Viajes - Hola {user[1]}")
        
        self.trip_service = TripService()
        self.res_service = ReservationService()
        self.setup_ui()

    def setup_ui(self):
        # Welcome Banner
        banner = ttk.Frame(self, bootstyle="info", padding=20)
        banner.pack(fill=X, pady=(0, 20))
        
        ttk.Label(banner, text=f"¡Hola de nuevo, {self.user[1]}!", font=("Helvetica", 24, "bold"), bootstyle="inverse-info").pack(side=LEFT)
        
        # Logout button in the banner (right side)
        ttk.Button(banner, text="Cerrar Sesión", bootstyle="light-outline", command=self.logout_callback).pack(side=RIGHT)
        
        ttk.Label(banner, text="Tu próxima aventura te espera", font=("Helvetica", 14, "italic"), bootstyle="inverse-info").pack(side=RIGHT, padx=20)

        # Notebook
        notebook = ttk.Notebook(self, bootstyle="primary")
        notebook.pack(fill=BOTH, expand=YES, padx=10, pady=10)

        self.tab_catalogo = ttk.Frame(notebook, padding=20)
        notebook.add(self.tab_catalogo, text='Catálogo de Viajes')
        self.setup_catalogo()

        self.tab_reservas = ttk.Frame(notebook, padding=20)
        notebook.add(self.tab_reservas, text='Mis Reservas')
        self.setup_mis_reservas()
        
        # Removed button from bottom

    def setup_catalogo(self):
        # Search area
        search_frame = ttk.Frame(self.tab_catalogo)
        search_frame.pack(fill=X, pady=(0, 10))
        
        ttk.Label(search_frame, text="🔍 Buscar Viaje:", font=("Helvetica", 10)).pack(side=LEFT)
        self.search_var = ttk.StringVar()
        self.search_var.trace("w", self.filtrar_catalogo)
        ttk.Entry(search_frame, textvariable=self.search_var).pack(side=LEFT, fill=X, expand=YES, padx=10)
        
        ttk.Button(search_frame, text="Refrescar", bootstyle="info-outline", command=self.cargar_catalogo).pack(side=RIGHT)

        # Table
        cols = ('ID', 'Destino', 'Fecha', 'Precio', 'Cupos')
        self.tree_viajes = ttk.Treeview(self.tab_catalogo, columns=cols, show='headings', bootstyle="success", height=12)
        
        for col in cols:
            self.tree_viajes.heading(col, text=col)
            self.tree_viajes.column(col, width=120)
            
        self.tree_viajes.pack(fill=BOTH, expand=YES)
        
        # Action
        ttk.Button(self.tab_catalogo, text="Reservar Seleccionado", bootstyle="success", command=self.reservar).pack(fill=X, pady=10)
        
        self.all_trips = [] 
        self.cargar_catalogo()

    def cargar_catalogo(self):
        self.all_trips = self.trip_service.obtener_viajes()
        self.filtrar_catalogo()

    def filtrar_catalogo(self, *args):
        query = self.search_var.get().lower()
        for item in self.tree_viajes.get_children():
            self.tree_viajes.delete(item)
            
        for viaje in self.all_trips:
            # viaje: (id, destino, fecha, ...)
            destino = str(viaje[1]).lower()
            if query in destino:
                self.tree_viajes.insert('', 'end', values=viaje)
    
    def reservar(self):
        selected = self.tree_viajes.selection()
        if not selected:
             from ttkbootstrap.toast import ToastNotification
             ToastNotification(title="Atención", message="Selecciona un viaje primero", duration=3000, bootstyle="warning").show_toast()
             return
             
        id_viaje = self.tree_viajes.item(selected[0])['values'][0]
        
        success, msg = self.res_service.crear_reserva(self.user[0], id_viaje)
        
        if success:
            from ttkbootstrap.toast import ToastNotification
            ToastNotification(title="¡Reserva Exitosa!", message=msg, duration=3000, bootstyle="success").show_toast()
            self.cargar_catalogo()
            self.cargar_reservas()
        else:
            messagebox.showerror("Error", msg)

    def setup_mis_reservas(self):
        # Header
        ttk.Label(self.tab_reservas, text="Mi Historial", font=("Helvetica", 18, "bold")).pack(anchor=W, pady=(0, 20))

        # Table
        cols = ('ID', 'Destino', 'Fecha', 'Precio')
        self.tree_reservas = ttk.Treeview(self.tab_reservas, columns=cols, show='headings', bootstyle="info", height=15)
        for col in cols:
            self.tree_reservas.heading(col, text=col)
            
        
        # Action Buttons (Pack first to ensure visibility at bottom)
        btn_frame = ttk.Frame(self.tab_reservas)
        btn_frame.pack(side=BOTTOM, fill=X, pady=20)

        ttk.Button(btn_frame, text="Actualizar Lista", bootstyle="secondary-outline", command=self.cargar_reservas).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Cancelar Reserva", bootstyle="danger", command=self.cancelar_reserva).pack(side=LEFT, padx=5)

        # Table (Pack last to fill remaining space)
        self.tree_reservas.pack(fill=BOTH, expand=YES)
        
        self.cargar_reservas()

    def cargar_catalogo(self):
        self.all_trips = self.trip_service.obtener_viajes()
        self.filtrar_catalogo()

    def filtrar_catalogo(self, *args):
        query = self.search_var.get().lower()
        for item in self.tree_viajes.get_children():
            self.tree_viajes.delete(item)
            
        for viaje in self.all_trips:
            # viaje: id, destino, fecha, duracion, precio, cupos
            # index 1 is destino
            destino = str(viaje[1]).lower()
            if query in destino:
                self.tree_viajes.insert('', 'end', values=(viaje[0], viaje[1], viaje[2], viaje[4], viaje[5]))

    def cargar_reservas(self):
        for item in self.tree_reservas.get_children():
            self.tree_reservas.delete(item)
        reservas = self.res_service.obtener_reservas_usuario(self.user[0])
        for r in reservas:
            self.tree_reservas.insert('', 'end', values=r)

    def cancelar_reserva(self):
        selected = self.tree_reservas.selection()
        if not selected:
             from ttkbootstrap.toast import ToastNotification
             ToastNotification(title="Atención", message="Selecciona una reserva para cancelar", duration=3000, bootstyle="warning").show_toast()
             return

        id_reserva = self.tree_reservas.item(selected[0])['values'][0]

        if messagebox.askyesno("Confirmar", "¿Estás seguro de cancelar esta reserva?"):
            success, msg = self.res_service.cancelar_reserva(id_reserva)
            if success:
                from ttkbootstrap.toast import ToastNotification
                ToastNotification(title="Cancelada", message=msg, duration=3000, bootstyle="primary").show_toast()
                self.cargar_reservas()
                self.cargar_catalogo() # To update cupos
            else:
                 messagebox.showerror("Error", msg)

    def reservar(self):
        selected = self.tree_viajes.selection()
        if not selected:
            messagebox.showwarning("Atención", "Por favor, selecciona un viaje de la lista para reservar.")
            return
        
        item = self.tree_viajes.item(selected[0])
        id_viaje = item['values'][0]

        if messagebox.askyesno("Confirmar", "¿Reservar este viaje?"):
            success, msg = self.res_service.crear_reserva(self.user[0], id_viaje)
            if success:
                messagebox.showinfo("Éxito", msg)
                self.cargar_catalogo()
                self.cargar_reservas()
            else:
                messagebox.showerror("Error", msg)


