import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from models.user_service import UserService

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from models.user_service import UserService

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from models.user_service import UserService

class LoginWindow(ttk.Frame):
    def __init__(self, parent, start_app_callback):
        super().__init__(parent, padding=30)
        self.pack(fill=BOTH, expand=YES)
        self.start_app_callback = start_app_callback
        self.service = UserService()
        self.setup_ui()

    def setup_ui(self):
        # Center Content Container (The "Card")
        # To center in a packed frame, we can use a center frame with place or pack+expand
        
        # Background
        self.configure(bootstyle="light") 
        
        # Card Frame
        card = ttk.Frame(self, padding=40, bootstyle="secondary")
        card.place(relx=0.5, rely=0.5, anchor=CENTER)
        
        # Logo/Title
        ttk.Label(card, text="✈", font=("Helvetica", 48), bootstyle="inverse-secondary").pack(pady=(0, 10))
        ttk.Label(card, text="Viajes Aventura", font=("Helvetica", 18, "bold"), bootstyle="inverse-secondary").pack(pady=(0, 30))

        # Email
        ttk.Label(card, text="Email", font=("Helvetica", 10), bootstyle="inverse-secondary").pack(fill=X, anchor=W)
        self.email = ttk.Entry(card, bootstyle="primary")
        self.email.pack(fill=X, pady=(5, 15))

        # Password
        ttk.Label(card, text="Contraseña", font=("Helvetica", 10), bootstyle="inverse-secondary").pack(fill=X, anchor=W)
        self.password = ttk.Entry(card, show="*", bootstyle="primary")
        self.password.pack(fill=X, pady=(5, 20))

        # Buttons
        ttk.Button(card, text="Iniciar Sesión", bootstyle="success", command=self.login).pack(fill=X, pady=5)
        ttk.Button(card, text="Crear Cuenta", bootstyle="info-outline", command=self.open_register).pack(fill=X, pady=5)
        
        # Footer
        ttk.Label(self, text="© 2024 Viajes Aventura Inc.", font=("Helvetica", 8), bootstyle="secondary").place(relx=0.5, rely=0.95, anchor=CENTER)

    def login(self):
        email = self.email.get()
        password = self.password.get()
        user = self.service.login(email, password)
        
        if user:
            self.start_app_callback(user) 
        else:
            messagebox.showerror("Error", "Credenciales incorrectas")

    def open_register(self):
        RegisterWindow(self.master) # Use master (root) for toplevels

class RegisterWindow:
    def __init__(self, parent):
        self.top = ttk.Toplevel(parent)
        self.top.title("Registro")
        self.service = UserService()
        self.geometry(350, 450)
        self.setup_ui()

    def geometry(self, width, height):
        screen_width = self.top.winfo_screenwidth()
        screen_height = self.top.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.top.geometry(f"{width}x{height}+{x}+{y}")

    def setup_ui(self):
        container = ttk.Frame(self.top, padding=30)
        container.pack(fill=BOTH, expand=YES)

        ttk.Label(container, text="Crear Cuenta", font=("Helvetica", 20, "bold"), bootstyle="primary").pack(pady=(0, 20))

        ttk.Label(container, text="Nombre").pack(fill=X, anchor=W)
        self.nombre = ttk.Entry(container)
        self.nombre.pack(fill=X, pady=(5, 15))

        ttk.Label(container, text="Email").pack(fill=X, anchor=W)
        self.email = ttk.Entry(container)
        self.email.pack(fill=X, pady=(5, 15))

        ttk.Label(container, text="Contraseña").pack(fill=X, anchor=W)
        self.password = ttk.Entry(container, show="*")
        self.password.pack(fill=X, pady=(5, 20))

        ttk.Button(container, text="Registrar", bootstyle="success", command=self.register).pack(fill=X, pady=10)

    def register(self):
        success, msg = self.service.registrar(
            self.nombre.get(), self.email.get(), self.password.get()
        )
        if success:
            messagebox.showinfo("Éxito", msg)
            self.top.destroy()
        else:
            messagebox.showerror("Error", msg)
