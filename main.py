from tkinter import messagebox
from backend.config import DatabaseConfig
from frontend.app import SistemaTabletasApp

def main():
    try:
        DatabaseConfig.inicializar_semillas()
        app = SistemaTabletasApp()
        app.mainloop()
    except Exception as e:
        messagebox.showerror(
            "Error de Conexión a SQL Server",
            f"No se pudo conectar a la base de datos. Verifica tu archivo .env y el servicio SQL Server.\n\nDetalle: {e}",
        )

if __name__ == "__main__":
    main()