import os
import pyodbc
import hashlib
from dotenv import load_dotenv

load_dotenv()

class DatabaseConfig:
    SERVER = os.getenv("DB_SERVER", "localhost")
    DATABASE = os.getenv("DB_NAME", "DB_TABLETAS_AREQUIPA")
    DRIVER = os.getenv("DB_DRIVER", "{ODBC Driver 17 for SQL Server}")
    AUTH_TYPE = os.getenv("DB_AUTH_TYPE", "SQL")
    USER = os.getenv("DB_USER", "sa")
    PASSWORD = os.getenv("DB_PASSWORD", "")

    @classmethod
    def get_connection(cls):
        if cls.AUTH_TYPE.upper() == "WINDOWS":
            conn_str = (
                f"DRIVER={cls.DRIVER};SERVER={cls.SERVER};DATABASE={cls.DATABASE};"
                f"Trusted_Connection=yes;TrustServerCertificate=yes;"
            )
        else:
            conn_str = (
                f"DRIVER={cls.DRIVER};SERVER={cls.SERVER};DATABASE={cls.DATABASE};"
                f"UID={cls.USER};PWD={cls.PASSWORD};TrustServerCertificate=yes;"
            )
        return pyodbc.connect(conn_str)

    @classmethod
    def inicializar_semillas(cls):
        conn = cls.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM usuarios")
            if cursor.fetchone()[0] == 0:
                pass_admin = hashlib.sha256("admin123".encode()).hexdigest()
                pass_docente = hashlib.sha256("docente123".encode()).hexdigest()
                cursor.executemany(
                    "INSERT INTO usuarios (id_usuario, nombre_completo, correo, clave, rol) VALUES (?, ?, ?, ?, ?)",
                    [
                        ("USR-001", "Administrador Principal", "admin@arequipa.edu.pe", pass_admin, "ADMINISTRADOR"),
                        ("USR-002", "Docente Auxiliar", "docente@arequipa.edu.pe", pass_docente, "DOCENTE"),
                    ],
                )
                conn.commit()
        finally:
            conn.close()