import hashlib
import uuid
import os
import csv
from datetime import datetime
from backend.config import DatabaseConfig
from backend.models import Usuario, Estudiante, Tableta, EstadoTableta, EstadoPrestamo, RolUsuario

class AuthService:
    @staticmethod
    def autenticar(correo: str, clave: str):
        clave_hash = hashlib.sha256(clave.encode()).hexdigest()
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id_usuario, nombre_completo, correo, clave, rol FROM usuarios WHERE correo=? AND clave=? AND activo=1",
                (correo, clave_hash),
            )
            row = cursor.fetchone()
            return Usuario(*row) if row else None
        finally:
            conn.close()

    @staticmethod
    def registrar_usuario(nombre_completo: str, correo: str, clave: str, rol: str) -> str:
        if not nombre_completo.strip() or "@" not in correo or len(clave) < 4:
            raise ValueError("Datos inválidos: verifica el correo y que la clave tenga al menos 4 caracteres.")
        RolUsuario(rol)
        clave_hash = hashlib.sha256(clave.encode()).hexdigest()
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            id_usr = f"USR-{uuid.uuid4().hex[:6].upper()}"
            cursor.execute(
                "INSERT INTO usuarios (id_usuario, nombre_completo, correo, clave, rol) VALUES (?, ?, ?, ?, ?)",
                (id_usr, nombre_completo.strip(), correo.strip().lower(), clave_hash, rol),
            )
            conn.commit()
            return id_usr
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def listar_usuarios():
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_usuario, nombre_completo, correo, rol FROM usuarios WHERE activo=1 ORDER BY nombre_completo")
            return cursor.fetchall()
        finally:
            conn.close()

class EstudianteService:
    @staticmethod
    def registrar_estudiante(dni: str, nombres: str, apellidos: str, grado: str, seccion: str) -> str:
        if len(dni.strip()) != 8 or not dni.isdigit():
            raise ValueError("El DNI debe contener exactamente 8 dígitos numéricos.")
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            id_est = f"EST-{uuid.uuid4().hex[:6].upper()}"
            cursor.execute(
                "INSERT INTO estudiantes (id_estudiante, dni, nombres, apellidos, grado, seccion) VALUES (?, ?, ?, ?, ?, ?)",
                (id_est, dni.strip(), nombres.strip(), apellidos.strip(), grado.strip(), seccion.strip()),
            )
            conn.commit()
            return id_est
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def listar_todos():
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_estudiante, dni, nombres, apellidos, grado, seccion FROM estudiantes WHERE activo=1 ORDER BY apellidos")
            return [Estudiante(*row) for row in cursor.fetchall()]
        finally:
            conn.close()
    @staticmethod
    def eliminar_estudiante(dni: str):
        if len(dni.strip()) != 8 or not dni.isdigit():
            raise ValueError("Ingresa un DNI válido de 8 dígitos.")
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT COUNT(*) FROM prestamos p
                INNER JOIN estudiantes e ON p.estudiante_id = e.id_estudiante
                WHERE e.dni = ? AND p.estado = 'ACTIVO'
                """,
                (dni.strip(),),
            )
            if cursor.fetchone()[0] > 0:
                raise ValueError("Operación denegada: el estudiante tiene una tableta prestada actualmente.")

            cursor.execute(
                "UPDATE estudiantes SET activo = 0 WHERE dni = ? AND activo = 1",
                (dni.strip(),),
            )
            if cursor.rowcount == 0:
                raise ValueError("No se encontró un estudiante activo con ese DNI.")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

class TabletaService:
    @staticmethod
    def registrar_tableta(numero_serie: str, modelo: str, marca: str = "Alldocube") -> str:
        if not numero_serie.strip() or not modelo.strip():
            raise ValueError("El número de serie y el modelo son obligatorios.")
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            id_tab = f"TAB-{uuid.uuid4().hex[:6].upper()}"
            cursor.execute(
                "INSERT INTO tabletas (id_tableta, numero_serie, marca, modelo, estado) VALUES (?, ?, ?, ?, ?)",
                (id_tab, numero_serie.strip().upper(), marca, modelo.strip(), EstadoTableta.DISPONIBLE.value),
            )
            conn.commit()
            return id_tab
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def listar_todas():
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_tableta, numero_serie, modelo, marca, estado FROM tabletas ORDER BY numero_serie")
            return [Tableta(*row) for row in cursor.fetchall()]
        finally:
            conn.close()

    @staticmethod
    def listar_disponibles():
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id_tableta, numero_serie, modelo, marca, estado FROM tabletas WHERE estado=? ORDER BY numero_serie",
                (EstadoTableta.DISPONIBLE.value,),
            )
            return [Tableta(*row) for row in cursor.fetchall()]
        finally:
            conn.close()

class PrestamoService:
    @staticmethod
    def registrar_prestamo(dni_estudiante: str, serie_tableta: str, usuario_id: str, fecha_estimada_str: str, obs: str = "") -> str:
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_estudiante FROM estudiantes WHERE dni=? AND activo=1", (dni_estudiante.strip(),))
            est_row = cursor.fetchone()
            if not est_row:
                raise ValueError(f"No existe un estudiante registrado con DNI {dni_estudiante}.")
            estudiante_id = est_row[0]

            cursor.execute("SELECT id_tableta, estado FROM tabletas WHERE numero_serie=?", (serie_tableta.strip().upper(),))
            tab_row = cursor.fetchone()
            if not tab_row:
                raise ValueError(f"No existe una tableta con serie {serie_tableta}.")
            tableta_id, estado_actual = tab_row
            if estado_actual != EstadoTableta.DISPONIBLE.value:
                raise ValueError(f"Operación denegada (RNF06): La tableta está en estado '{estado_actual}'.")

            cursor.execute(
                "SELECT COUNT(*) FROM prestamos WHERE estudiante_id=? AND estado=?",
                (estudiante_id, EstadoPrestamo.ACTIVO.value),
            )
            if cursor.fetchone()[0] > 0:
                raise ValueError("El estudiante ya tiene una tableta asignada actualmente.")

            fecha_estimada = datetime.strptime(fecha_estimada_str.strip(), "%Y-%m-%d")
            id_prestamo = f"PRST-{uuid.uuid4().hex[:6].upper()}"

            cursor.execute(
                """
                INSERT INTO prestamos (id_prestamo, estudiante_id, tableta_id, usuario_id, fecha_prestamo, fecha_dev_estimada, observaciones, estado)
                VALUES (?, ?, ?, ?, GETDATE(), ?, ?, ?)
                """,
                (id_prestamo, estudiante_id, tableta_id, usuario_id, fecha_estimada, obs, EstadoPrestamo.ACTIVO.value),
            )
            cursor.execute("UPDATE tabletas SET estado=? WHERE id_tableta=?", (EstadoTableta.PRESTADA.value, tableta_id))
            conn.commit()
            return id_prestamo
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def registrar_devolucion(serie_tableta: str, observaciones: str = ""):
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT p.id_prestamo, p.tableta_id
                FROM prestamos p
                INNER JOIN tabletas t ON p.tableta_id = t.id_tableta
                WHERE t.numero_serie=? AND p.estado=?
                """,
                (serie_tableta.strip().upper(), EstadoPrestamo.ACTIVO.value),
            )
            row = cursor.fetchone()
            if not row:
                raise ValueError("No se encontró un préstamo activo para ese número de serie.")

            id_prestamo, tableta_id = row
            cursor.execute(
                "UPDATE prestamos SET fecha_dev_real=GETDATE(), observaciones=?, estado=? WHERE id_prestamo=?",
                (observaciones, EstadoPrestamo.DEVUELTO.value, id_prestamo),
            )
            cursor.execute("UPDATE tabletas SET estado=? WHERE id_tableta=?", (EstadoTableta.DISPONIBLE.value, tableta_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def listar_activos():
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                SELECT p.id_prestamo, e.dni, e.nombres + ' ' + e.apellidos, e.grado + ' ' + e.seccion,
                       t.numero_serie, t.modelo, CONVERT(VARCHAR(16), p.fecha_prestamo, 120),
                       CONVERT(VARCHAR(10), p.fecha_dev_estimada, 120)
                FROM prestamos p
                INNER JOIN estudiantes e ON p.estudiante_id = e.id_estudiante
                INNER JOIN tabletas t ON p.tableta_id = t.id_tableta
                WHERE p.estado = 'ACTIVO'
                ORDER BY p.fecha_prestamo DESC
                """
            )
            return cursor.fetchall()
        finally:
            conn.close()

class IncidenciaMantenimientoService:
    @staticmethod
    def registrar_incidencia(serie_tableta: str, usuario_id: str, tipo: str, descripcion: str):
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_tableta FROM tabletas WHERE numero_serie=?", (serie_tableta.strip().upper(),))
            row = cursor.fetchone()
            if not row:
                raise ValueError("Número de serie no encontrado.")
            tableta_id = row[0]

            id_inc = f"INC-{uuid.uuid4().hex[:6].upper()}"
            cursor.execute(
                "INSERT INTO incidencias (id_incidencia, tableta_id, usuario_id, fecha_reporte, tipo_incidencia, descripcion) VALUES (?, ?, ?, GETDATE(), ?, ?)",
                (id_inc, tableta_id, usuario_id, tipo, descripcion),
            )
            cursor.execute("UPDATE tabletas SET estado=? WHERE id_tableta=?", (EstadoTableta.CON_INCIDENCIA.value, tableta_id))
            conn.commit()
            return id_inc
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def registrar_mantenimiento(serie_tableta: str, usuario_id: str, descripcion: str, costo: float):
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_tableta FROM tabletas WHERE numero_serie=?", (serie_tableta.strip().upper(),))
            row = cursor.fetchone()
            if not row:
                raise ValueError("Número de serie no encontrado.")
            tableta_id = row[0]

            id_mant = f"MNT-{uuid.uuid4().hex[:6].upper()}"
            cursor.execute(
                "INSERT INTO mantenimientos (id_mantenimiento, tableta_id, usuario_id, fecha_inicio, descripcion, costo) VALUES (?, ?, ?, GETDATE(), ?, ?)",
                (id_mant, tableta_id, usuario_id, descripcion, costo),
            )
            cursor.execute("UPDATE tabletas SET estado=? WHERE id_tableta=?", (EstadoTableta.EN_MANTENIMIENTO.value, tableta_id))
            conn.commit()
            return id_mant
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def finalizar_mantenimiento(serie_tableta: str):
        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id_tableta FROM tabletas WHERE numero_serie=?", (serie_tableta.strip().upper(),))
            row = cursor.fetchone()
            if not row:
                raise ValueError("Número de serie no encontrado.")
            tableta_id = row[0]

            cursor.execute("UPDATE mantenimientos SET fecha_fin=GETDATE() WHERE tableta_id=? AND fecha_fin IS NULL", (tableta_id,))
            cursor.execute("UPDATE tabletas SET estado=? WHERE id_tableta=?", (EstadoTableta.DISPONIBLE.value, tableta_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

class ReporteService:
    @staticmethod
    def exportar_csv(tipo_reporte: str) -> str:
        os.makedirs("reportes", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta = f"reportes/reporte_{tipo_reporte}_{timestamp}.csv"

        consultas = {
            "tabletas": "SELECT id_tableta, numero_serie, marca, modelo, estado FROM tabletas",
            "asignaciones": """
                SELECT p.id_prestamo, e.dni, e.nombres + ' ' + e.apellidos AS estudiante, e.grado, e.seccion,
                       t.numero_serie, p.fecha_prestamo, p.fecha_dev_estimada, p.fecha_dev_real, p.estado
                FROM prestamos p
                JOIN estudiantes e ON p.estudiante_id = e.id_estudiante
                JOIN tabletas t ON p.tableta_id = t.id_tableta
            """,
            "incidencias": """
                SELECT i.id_incidencia, t.numero_serie, i.fecha_reporte, i.tipo_incidencia, i.descripcion
                FROM incidencias i JOIN tabletas t ON i.tableta_id = t.id_tableta
            """,
            "mantenimientos": """
                SELECT m.id_mantenimiento, t.numero_serie, m.fecha_inicio, m.fecha_fin, m.descripcion, m.costo
                FROM mantenimientos m JOIN tabletas t ON m.tableta_id = t.id_tableta
            """,
        }

        if tipo_reporte not in consultas:
            raise ValueError("Tipo de reporte inválido.")

        conn = DatabaseConfig.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(consultas[tipo_reporte])
            filas = cursor.fetchall()
            cabeceras = [col[0] for col in cursor.description]

            with open(ruta, mode="w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(cabeceras)
                writer.writerows(filas)
            return ruta
        finally:
            conn.close()