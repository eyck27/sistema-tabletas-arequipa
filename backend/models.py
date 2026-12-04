from enum import Enum
from datetime import datetime

class RolUsuario(Enum):
    ADMINISTRADOR = "ADMINISTRADOR"
    DOCENTE = "DOCENTE"
    PERSONAL_ADMINISTRATIVO = "PERSONAL_ADMINISTRATIVO"

class EstadoTableta(Enum):
    DISPONIBLE = "DISPONIBLE"
    PRESTADA = "PRESTADA"
    EN_MANTENIMIENTO = "EN_MANTENIMIENTO"
    CON_INCIDENCIA = "CON_INCIDENCIA"

class EstadoPrestamo(Enum):
    ACTIVO = "ACTIVO"
    DEVUELTO = "DEVUELTO"
    CON_RETRASO = "CON_RETRASO"

class Usuario:
    def __init__(self, id_usuario: str, nombre_completo: str, correo: str, clave: str, rol: RolUsuario):
        self.__id_usuario = id_usuario
        self.__nombre_completo = nombre_completo
        self.__correo = correo
        self.__clave = clave
        self.__rol = rol if isinstance(rol, RolUsuario) else RolUsuario(rol)

    @property
    def id_usuario(self) -> str: return self.__id_usuario
    @property
    def nombre_completo(self) -> str: return self.__nombre_completo
    @property
    def correo(self) -> str: return self.__correo
    @property
    def rol(self) -> RolUsuario: return self.__rol

class Estudiante:
    def __init__(self, id_estudiante: str, dni: str, nombres: str, apellidos: str, grado: str, seccion: str):
        self.__id_estudiante = id_estudiante
        self.__dni = dni
        self.__nombres = nombres
        self.__apellidos = apellidos
        self.__grado = grado
        self.__seccion = seccion

    @property
    def id_estudiante(self) -> str: return self.__id_estudiante
    @property
    def dni(self) -> str: return self.__dni
    @property
    def nombres(self) -> str: return self.__nombres
    @property
    def apellidos(self) -> str: return self.__apellidos
    @property
    def grado(self) -> str: return self.__grado
    @property
    def seccion(self) -> str: return self.__seccion

class Tableta:
    def __init__(self, id_tableta: str, numero_serie: str, modelo: str, marca: str = "Alldocube", estado: EstadoTableta = EstadoTableta.DISPONIBLE):
        self.__id_tableta = id_tableta
        self.__numero_serie = numero_serie
        self.__marca = marca
        self.__modelo = modelo
        self.__estado = estado if isinstance(estado, EstadoTableta) else EstadoTableta(estado)

    @property
    def id_tableta(self) -> str: return self.__id_tableta
    @property
    def numero_serie(self) -> str: return self.__numero_serie
    @property
    def marca(self) -> str: return self.__marca
    @property
    def modelo(self) -> str: return self.__modelo
    @property
    def estado(self) -> EstadoTableta: return self.__estado

    def es_disponible(self) -> bool:
        return self.__estado == EstadoTableta.DISPONIBLE

class Prestamo:
    def __init__(self, id_prestamo: str, estudiante_id: str, tableta_id: str, usuario_id: str,
                 fecha_prestamo: datetime, fecha_dev_estimada: datetime, fecha_dev_real: datetime = None,
                 observaciones: str = "", estado: EstadoPrestamo = EstadoPrestamo.ACTIVO):
        self.id_prestamo = id_prestamo
        self.estudiante_id = estudiante_id
        self.tableta_id = tableta_id
        self.usuario_id = usuario_id
        self.fecha_prestamo = fecha_prestamo
        self.fecha_dev_estimada = fecha_dev_estimada
        self.fecha_dev_real = fecha_dev_real
        self.observaciones = observaciones
        self.estado = estado if isinstance(estado, EstadoPrestamo) else EstadoPrestamo(estado)

class Incidencia:
    def __init__(self, id_incidencia: str, tableta_id: str, usuario_id: str, fecha_reporte: datetime, tipo_incidencia: str, descripcion: str):
        self.id_incidencia = id_incidencia
        self.tableta_id = tableta_id
        self.usuario_id = usuario_id
        self.fecha_reporte = fecha_reporte
        self.tipo_incidencia = tipo_incidencia
        self.descripcion = descripcion

class Mantenimiento:
    def __init__(self, id_mantenimiento: str, tableta_id: str, usuario_id: str, fecha_inicio: datetime,
                 fecha_fin: datetime = None, descripcion: str = "", costo: float = 0.0):
        self.id_mantenimiento = id_mantenimiento
        self.tableta_id = tableta_id
        self.usuario_id = usuario_id
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.descripcion = descripcion
        self.costo = costo