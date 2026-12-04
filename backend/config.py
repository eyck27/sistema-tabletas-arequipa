import os
import hashlib
import pyodbc
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)


class DatabaseConfig:
    SERVER = os.getenv("DB_SERVER", "DESKTOP-3S0UFHK").strip()
    DATABASE = os.getenv("DB_NAME", "DB_TABLETAS_AREQUIPA").strip()
    DRIVER = os.getenv("DB_DRIVER", "{ODBC Driver 17 for SQL Server}").strip()
    AUTH_TYPE = os.getenv("DB_AUTH_TYPE", "WINDOWS").strip().upper()
    USER = os.getenv("DB_USER", "").strip()
    PASSWORD = os.getenv("DB_PASSWORD", "").strip()

    @classmethod
    def get_connection(cls) -> pyodbc.Connection:
        if cls.AUTH_TYPE == "WINDOWS":
            conn_str = (
                f"DRIVER={cls.DRIVER};"
                f"SERVER={cls.SERVER};"
                f"DATABASE={cls.DATABASE};"
                f"Trusted_Connection=yes;"
                f"TrustServerCertificate=yes;"
            )
        else:
            conn_str = (
                f"DRIVER={cls.DRIVER};"
                f"SERVER={cls.SERVER};"
                f"DATABASE={cls.DATABASE};"
                f"UID={cls.USER};"
                f"PWD={cls.PASSWORD};"
                f"TrustServerCertificate=yes;"
            )
        return pyodbc.connect(conn_str, timeout=5)

    @classmethod
    def test_connection(cls) -> tuple[bool, str]:
        try:
            with cls.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
            return True, "Conexión exitosa a SQL Server."
        except pyodbc.Error as exc:
            return False, str(exc)

    @classmethod
    def inicializar_semillas(cls) -> None:
        clave_hash = hashlib.sha256("admin123".encode("utf-8")).hexdigest()
        with cls.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM usuarios WHERE correo = ?",
                ("admin@arequipa.edu.pe",),
            )
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO usuarios (id_usuario, nombre_completo, correo, clave, rol, activo)
                    VALUES (?, ?, ?, ?, 'ADMINISTRADOR', 1)
                    """,
                    ("USR-ADMIN1", "Administrador Principal", "admin@arequipa.edu.pe", clave_hash),
                )
                conn.commit()