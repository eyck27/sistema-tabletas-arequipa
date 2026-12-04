import customtkinter as ctk
from tkinter import ttk, messagebox
from backend.services import (
    AuthService,
    EstudianteService,
    TabletaService,
    PrestamoService,
    IncidenciaMantenimientoService,
    ReporteService,
)

class BaseView(ctk.CTkFrame):
    def __init__(self, master, usuario_actual):
        super().__init__(master, fg_color="transparent")
        self.usuario_actual = usuario_actual

    def crear_tabla(self, parent, columnas):
        frame_tabla = ctk.CTkFrame(parent)
        frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1E293B", foreground="white", fieldbackground="#1E293B", rowheight=28)
        style.configure("Treeview.Heading", background="#0F172A", foreground="#38BDF8", font=("Segoe UI", 10, "bold"))

        tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings")
        for col in columnas:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=130)
        tree.pack(fill="both", expand=True)
        return tree

class EstudiantesView(BaseView):
    def __init__(self, master, usuario_actual):
        super().__init__(master, usuario_actual)
        ctk.CTkLabel(self, text="Gestión de Estudiantes", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=10, pady=(5, 10))

        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=10, pady=5)

        self.ent_dni = ctk.CTkEntry(form, placeholder_text="DNI (8 dígitos)", width=140)
        self.ent_dni.pack(side="left", padx=5, pady=10)
        self.ent_nom = ctk.CTkEntry(form, placeholder_text="Nombres", width=180)
        self.ent_nom.pack(side="left", padx=5, pady=10)
        self.ent_ape = ctk.CTkEntry(form, placeholder_text="Apellidos", width=180)
        self.ent_ape.pack(side="left", padx=5, pady=10)
        self.ent_grado = ctk.CTkEntry(form, placeholder_text="Grado (ej. 3ro)", width=110)
        self.ent_grado.pack(side="left", padx=5, pady=10)
        self.ent_sec = ctk.CTkEntry(form, placeholder_text="Sección (ej. A)", width=100)
        self.ent_sec.pack(side="left", padx=5, pady=10)

        ctk.CTkButton(form, text="Registrar", command=self.guardar, fg_color="#0284C7").pack(side="left", padx=10)
        self.tree = self.crear_tabla(self, ("ID", "DNI", "Nombres", "Apellidos", "Grado", "Sección"))
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for e in EstudianteService.listar_todos():
            self.tree.insert("", "end", values=(e.id_estudiante, e.dni, e.nombres, e.apellidos, e.grado, e.seccion))

    def guardar(self):
        try:
            EstudianteService.registrar_estudiante(
                self.ent_dni.get(), self.ent_nom.get(), self.ent_ape.get(), self.ent_grado.get(), self.ent_sec.get()
            )
            messagebox.showinfo("Éxito", "Estudiante registrado correctamente.")
            for ent in (self.ent_dni, self.ent_nom, self.ent_ape, self.ent_grado, self.ent_sec):
                ent.delete(0, "end")
            self.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", str(e))

class TabletasView(BaseView):
    def __init__(self, master, usuario_actual):
        super().__init__(master, usuario_actual)
        ctk.CTkLabel(self, text="Inventario de Tabletas Alldocube", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=10, pady=(5, 10))

        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=10, pady=5)

        self.ent_serie = ctk.CTkEntry(form, placeholder_text="Número de Serie (ej. ALLD-001)", width=220)
        self.ent_serie.pack(side="left", padx=8, pady=10)
        self.ent_modelo = ctk.CTkEntry(form, placeholder_text="Modelo (ej. iPlay 50)", width=200)
        self.ent_modelo.pack(side="left", padx=8, pady=10)

        ctk.CTkButton(form, text="Registrar Tableta", command=self.guardar, fg_color="#0284C7").pack(side="left", padx=8)
        ctk.CTkButton(form, text="Ver Solo Disponibles", command=lambda: self.cargar_datos(True), fg_color="#059669").pack(side="left", padx=5)
        ctk.CTkButton(form, text="Ver Todas", command=lambda: self.cargar_datos(False), fg_color="#475569").pack(side="left", padx=5)

        self.tree = self.crear_tabla(self, ("ID", "N° Serie", "Marca", "Modelo", "Estado"))
        self.cargar_datos()

    def cargar_datos(self, solo_disp=False):
        for item in self.tree.get_children():
            self.tree.delete(item)
        lista = TabletaService.listar_disponibles() if solo_disp else TabletaService.listar_todas()
        for t in lista:
            self.tree.insert("", "end", values=(t.id_tableta, t.numero_serie, t.marca, t.modelo, t.estado.value))

    def guardar(self):
        try:
            TabletaService.registrar_tableta(self.ent_serie.get(), self.ent_modelo.get())
            messagebox.showinfo("Éxito", "Tableta registrada en inventario.")
            self.ent_serie.delete(0, "end")
            self.ent_modelo.delete(0, "end")
            self.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", str(e))

class PrestamosView(BaseView):
    def __init__(self, master, usuario_actual):
        super().__init__(master, usuario_actual)
        ctk.CTkLabel(self, text="Control de Préstamos y Devoluciones", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=10, pady=(5, 10))

        form_asig = ctk.CTkFrame(self)
        form_asig.pack(fill="x", padx=10, pady=5)

        self.ent_dni = ctk.CTkEntry(form_asig, placeholder_text="DNI Estudiante", width=150)
        self.ent_dni.pack(side="left", padx=5, pady=10)
        self.ent_serie = ctk.CTkEntry(form_asig, placeholder_text="N° Serie Tableta", width=180)
        self.ent_serie.pack(side="left", padx=5, pady=10)
        self.ent_fecha = ctk.CTkEntry(form_asig, placeholder_text="Dev. Estimada (YYYY-MM-DD)", width=180)
        self.ent_fecha.pack(side="left", padx=5, pady=10)
        self.ent_obs = ctk.CTkEntry(form_asig, placeholder_text="Observaciones", width=180)
        self.ent_obs.pack(side="left", padx=5, pady=10)

        ctk.CTkButton(form_asig, text="Asignar Tableta", command=self.asignar, fg_color="#0284C7").pack(side="left", padx=8)

        form_dev = ctk.CTkFrame(self)
        form_dev.pack(fill="x", padx=10, pady=5)

        self.ent_dev_serie = ctk.CTkEntry(form_dev, placeholder_text="N° Serie a Devolver", width=200)
        self.ent_dev_serie.pack(side="left", padx=5, pady=10)
        self.ent_dev_obs = ctk.CTkEntry(form_dev, placeholder_text="Estado de recepción", width=260)
        self.ent_dev_obs.pack(side="left", padx=5, pady=10)

        ctk.CTkButton(form_dev, text="Registrar Devolución", command=self.devolver, fg_color="#D97706").pack(side="left", padx=8)

        self.tree = self.crear_tabla(self, ("ID Préstamo", "DNI", "Estudiante", "Grado/Sec", "Serie", "Modelo", "F. Préstamo", "F. Estimada"))
        self.cargar_activos()

    def cargar_activos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in PrestamoService.listar_activos():
            self.tree.insert("", "end", values=tuple(row))

    def asignar(self):
        try:
            PrestamoService.registrar_prestamo(
                self.ent_dni.get(), self.ent_serie.get(), self.usuario_actual.id_usuario, self.ent_fecha.get(), self.ent_obs.get()
            )
            messagebox.showinfo("Asignación Exitosa", "La tableta ha sido asignada al estudiante.")
            self.cargar_activos()
        except Exception as e:
            messagebox.showerror("Error de Integridad", str(e))

    def devolver(self):
        try:
            PrestamoService.registrar_devolucion(self.ent_dev_serie.get(), self.ent_dev_obs.get())
            messagebox.showinfo("Devolución Registrada", "Tableta liberada y disponible nuevamente.")
            self.ent_dev_serie.delete(0, "end")
            self.cargar_activos()
        except Exception as e:
            messagebox.showerror("Error", str(e))

class TallerView(BaseView):
    def __init__(self, master, usuario_actual):
        super().__init__(master, usuario_actual)
        ctk.CTkLabel(self, text="Incidencias Técnicas y Mantenimiento", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=10, pady=(5, 10))

        f_inc = ctk.CTkFrame(self)
        f_inc.pack(fill="x", padx=10, pady=8)
        ctk.CTkLabel(f_inc, text="Reportar Incidencia:", font=("Segoe UI", 13, "bold")).pack(side="left", padx=10)
        self.inc_serie = ctk.CTkEntry(f_inc, placeholder_text="N° Serie Tableta", width=160)
        self.inc_serie.pack(side="left", padx=5, pady=10)
        self.inc_tipo = ctk.CTkEntry(f_inc, placeholder_text="Tipo (Pantalla, Batería...)", width=180)
        self.inc_tipo.pack(side="left", padx=5, pady=10)
        self.inc_desc = ctk.CTkEntry(f_inc, placeholder_text="Descripción del fallo", width=240)
        self.inc_desc.pack(side="left", padx=5, pady=10)
        ctk.CTkButton(f_inc, text="Registrar Incidencia", command=self.reg_incidencia, fg_color="#DC2626").pack(side="left", padx=8)

        f_mnt = ctk.CTkFrame(self)
        f_mnt.pack(fill="x", padx=10, pady=8)
        ctk.CTkLabel(f_mnt, text="Ingreso a Taller:", font=("Segoe UI", 13, "bold")).pack(side="left", padx=10)
        self.mnt_serie = ctk.CTkEntry(f_mnt, placeholder_text="N° Serie Tableta", width=160)
        self.mnt_serie.pack(side="left", padx=5, pady=10)
        self.mnt_desc = ctk.CTkEntry(f_mnt, placeholder_text="Trabajo técnico a realizar", width=240)
        self.mnt_desc.pack(side="left", padx=5, pady=10)
        self.mnt_costo = ctk.CTkEntry(f_mnt, placeholder_text="Costo S/ (ej. 45.00)", width=130)
        self.mnt_costo.pack(side="left", padx=5, pady=10)
        ctk.CTkButton(f_mnt, text="Enviar a Mantenimiento", command=self.reg_mantenimiento, fg_color="#D97706").pack(side="left", padx=5)
        ctk.CTkButton(f_mnt, text="Finalizar y Liberar", command=self.fin_mantenimiento, fg_color="#059669").pack(side="left", padx=5)

    def reg_incidencia(self):
        try:
            IncidenciaMantenimientoService.registrar_incidencia(
                self.inc_serie.get(), self.usuario_actual.id_usuario, self.inc_tipo.get(), self.inc_desc.get()
            )
            messagebox.showinfo("Registrado", "Incidencia guardada. Estado cambiado a CON_INCIDENCIA.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def reg_mantenimiento(self):
        try:
            costo = float(self.mnt_costo.get() or 0.0)
            IncidenciaMantenimientoService.registrar_mantenimiento(
                self.mnt_serie.get(), self.usuario_actual.id_usuario, self.mnt_desc.get(), costo
            )
            messagebox.showinfo("En Taller", "Tableta ingresada a mantenimiento.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def fin_mantenimiento(self):
        try:
            IncidenciaMantenimientoService.finalizar_mantenimiento(self.mnt_serie.get())
            messagebox.showinfo("Operativa", "Mantenimiento concluido. Tableta DISPONIBLE.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

class UsuariosView(BaseView):
    def __init__(self, master, usuario_actual):
        super().__init__(master, usuario_actual)
        ctk.CTkLabel(self, text="Administración de Usuarios y Roles (RF17)", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=10, pady=(5, 10))

        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=10, pady=5)

        self.ent_nom = ctk.CTkEntry(form, placeholder_text="Nombre Completo", width=210)
        self.ent_nom.pack(side="left", padx=5, pady=10)
        self.ent_correo = ctk.CTkEntry(form, placeholder_text="Correo Institucional", width=200)
        self.ent_correo.pack(side="left", padx=5, pady=10)
        self.ent_clave = ctk.CTkEntry(form, placeholder_text="Contraseña", show="*", width=140)
        self.ent_clave.pack(side="left", padx=5, pady=10)
        self.cmb_rol = ctk.CTkOptionMenu(form, values=["DOCENTE", "PERSONAL_ADMINISTRATIVO", "ADMINISTRADOR"], width=180)
        self.cmb_rol.pack(side="left", padx=5, pady=10)

        ctk.CTkButton(form, text="Crear Usuario", command=self.guardar, fg_color="#0284C7").pack(side="left", padx=8)
        self.tree = self.crear_tabla(self, ("ID Usuario", "Nombre Completo", "Correo", "Rol"))
        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in AuthService.listar_usuarios():
            self.tree.insert("", "end", values=tuple(row))

    def guardar(self):
        try:
            AuthService.registrar_usuario(self.ent_nom.get(), self.ent_correo.get(), self.ent_clave.get(), self.cmb_rol.get())
            messagebox.showinfo("Éxito", "Usuario creado correctamente.")
            for ent in (self.ent_nom, self.ent_correo, self.ent_clave):
                ent.delete(0, "end")
            self.cargar_datos()
        except Exception as e:
            messagebox.showerror("Error", str(e))

class ReportesView(BaseView):
    def __init__(self, master, usuario_actual):
        super().__init__(master, usuario_actual)
        ctk.CTkLabel(self, text="Generación de Reportes Institucionales (CSV / Excel)", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=10, pady=(5, 20))

        botones = [
            ("Exportar Inventario General de Tabletas", "tabletas"),
            ("Exportar Historial de Asignaciones y Préstamos", "asignaciones"),
            ("Exportar Registro de Incidencias Técnicas", "incidencias"),
            ("Exportar Informe de Mantenimientos y Costos", "mantenimientos"),
        ]
        for texto, clave in botones:
            ctk.CTkButton(
                self, text=texto, height=45, width=420, font=("Segoe UI", 14, "bold"),
                command=lambda c=clave: self.exportar(c)
            ).pack(anchor="w", padx=20, pady=10)

    def exportar(self, tipo):
        try:
            ruta = ReporteService.exportar_csv(tipo)
            messagebox.showinfo("Reporte Generado", f"Archivo exportado exitosamente en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", str(e))