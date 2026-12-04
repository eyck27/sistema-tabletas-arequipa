import customtkinter as ctk
from tkinter import messagebox
from backend.services import AuthService
from backend.models import RolUsuario
from frontend.views import EstudiantesView, TabletasView, PrestamosView, TallerView, UsuariosView, ReportesView

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SistemaTabletasApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Gestión de Tabletas - I.E. Señor de Arequipa")
        self.geometry("1180x700")
        self.usuario_actual = None
        self.mostrar_login()

    def limpiar_ventana(self):
        for widget in self.winfo_children():
            widget.destroy()

    def mostrar_login(self):
        self.limpiar_ventana()
        frame = ctk.CTkFrame(self, width=400, height=420, corner_radius=15)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(frame, text="I.E. SEÑOR DE AREQUIPA", font=("Segoe UI", 22, "bold"), text_color="#38BDF8").pack(pady=(35, 5), padx=40)
        ctk.CTkLabel(frame, text="Control de Tabletas Alldocube", font=("Segoe UI", 13), text_color="#94A3B8").pack(pady=(0, 25))

        self.ent_correo = ctk.CTkEntry(frame, placeholder_text="Correo institucional", width=280, height=38)
        self.ent_correo.pack(pady=10)
        self.ent_correo.insert(0, "admin@arequipa.edu.pe")

        self.ent_clave = ctk.CTkEntry(frame, placeholder_text="Contraseña", show="*", width=280, height=38)
        self.ent_clave.pack(pady=10)
        self.ent_clave.insert(0, "admin123")

        ctk.CTkButton(frame, text="Ingresar al Sistema", width=280, height=40, font=("Segoe UI", 14, "bold"), command=self.procesar_login).pack(pady=25)

    def procesar_login(self):
        user = AuthService.autenticar(self.ent_correo.get().strip(), self.ent_clave.get().strip())
        if user:
            self.usuario_actual = user
            self.mostrar_dashboard()
        else:
            messagebox.showerror("Acceso Denegado", "Correo o contraseña incorrectos.")

    def mostrar_dashboard(self):
        self.limpiar_ventana()

        sidebar = ctk.CTkFrame(self, width=230, corner_radius=0)
        sidebar.pack(side="left", fill="y")

        ctk.CTkLabel(sidebar, text="TABLETAS\nAREQUIPA", font=("Segoe UI", 20, "bold"), text_color="#38BDF8").pack(pady=(25, 10))
        ctk.CTkLabel(
            sidebar,
            text=f"{self.usuario_actual.nombre_completo}\n({self.usuario_actual.rol.value})",
            font=("Segoe UI", 11),
            text_color="#94A3B8",
        ).pack(pady=(0, 25), padx=10)

        self.area_contenido = ctk.CTkFrame(self, fg_color="transparent")
        self.area_contenido.pack(side="right", fill="both", expand=True, padx=15, pady=15)

        menu = [
            ("Estudiantes", EstudiantesView),
            ("Tabletas Alldocube", TabletasView),
            ("Préstamos y Devolución", PrestamosView),
            ("Incidencias y Taller", TallerView),
        ]

        if self.usuario_actual.rol == RolUsuario.ADMINISTRADOR:
            menu.append(("Usuarios y Roles", UsuariosView))
            menu.append(("Reportes Institucionales", ReportesView))

        for texto, clase_vista in menu:
            ctk.CTkButton(
                sidebar, text=texto, width=190, height=38, anchor="w",
                command=lambda v=clase_vista: self.cambiar_vista(v)
            ).pack(pady=6, padx=15)

        ctk.CTkButton(
            sidebar, text="Cerrar Sesión", width=190, height=36, fg_color="#991B1B", hover_color="#7F1D1D",
            command=self.mostrar_login
        ).pack(side="bottom", pady=20, padx=15)

        self.cambiar_vista(TabletasView)

    def cambiar_vista(self, clase_vista):
        for w in self.area_contenido.winfo_children():
            w.destroy()
        vista = clase_vista(self.area_contenido, self.usuario_actual)
        vista.pack(fill="both", expand=True)
