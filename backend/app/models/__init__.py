import enum

from .empleado import Empleado
from .solicitud_vacaciones import SolicitudVacaciones
from .historial_estado import HistorialEstado


class Rol(str, enum.Enum):
    EMPLEADO = "EMPLEADO"
    JEFE = "JEFE"
    RRHH = "RRHH"


class TipoSolicitud(str, enum.Enum):
    VACACIONES = "VACACIONES"
    PERMISO = "PERMISO"
    OTRO = "OTRO"


class EstadoSolicitud(str, enum.Enum):
    PENDIENTE_JEFE = "PENDIENTE_JEFE"
    RECHAZADA_JEFE = "RECHAZADA_JEFE"
    PENDIENTE_RRHH = "PENDIENTE_RRHH"
    CONFIRMADA_RRHH = "CONFIRMADA_RRHH"
    RECHAZADA_RRHH = "RECHAZADA_RRHH"


__all__ = [
    "Empleado",
    "SolicitudVacaciones",
    "HistorialEstado",
    "Rol",
    "TipoSolicitud",
    "EstadoSolicitud",
]
