import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ui.login import LoginWindow
from ui.admin_dashboard import AdminDashboard
from ui.client_dashboard import ClientDashboard

class MainApplication:
    def __init__(self):
        self.root = ttk.Window(themename="flatly")
        self.root.title("Viajes Aventura")
        self.root.geometry("400x500") # Initial size for login
        self.center_window(400, 500)
        
        self.current_app = None
        self.show_login()

    def center_window(self, width, height):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def show_login(self):
        self.clear_window()
        self.root.geometry("400x500")
        self.center_window(400, 500)
        self.current_app = LoginWindow(self.root, self.on_login_success)

    def on_login_success(self, user):
        self.clear_window()
        self.currentUser = user
        # user[4] is role
        if user[4] == 'admin':
            self.root.geometry("900x600")
            self.center_window(900, 600)
            self.current_app = AdminDashboard(self.root, user, self.logout)
        else:
            self.root.geometry("900x600")
            self.center_window(900, 600)
            self.current_app = ClientDashboard(self.root, user, self.logout)

    def logout(self):
        self.currentUser = None
        self.show_login()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def start(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = MainApplication()
    app.start()
