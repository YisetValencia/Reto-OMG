from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict

from app.models import *


class EmpleadoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nombre: str
    rol: Rol
    id_jefe: Optional[str]
    dias_disponibles: float


class HistorialEstadoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    estado_anterior: Optional[str]
    estado_nuevo: str
    id_actor: str
    rol_actor: Rol
    comentario: Optional[str]
    fecha_creacion: Optional[datetime] = None


class SolicitudSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    id_empleado: str
    empleado: EmpleadoSalida

    fecha_inicio: date
    fecha_fin: date

    tipo: TipoSolicitud
    motivo: Optional[str]

    dias_habiles: int

    estado: EstadoSolicitud

    comentario_jefe: Optional[str]
    comentario_rrhh: Optional[str]

    resumen_ia: Optional[str] = None

    fecha_creacion: Optional[datetime] = None

    historial: List[HistorialEstadoSalida] = []


class CrearSolicitudEntrada(BaseModel):
    id_empleado: str

    fecha_inicio: date
    fecha_fin: date

    tipo: TipoSolicitud = TipoSolicitud.VACACIONES

    motivo: Optional[str] = None


class AccionJefeEntrada(BaseModel):
    accion: str  # "aprobar" | "rechazar"

    id_actor: str

    comentario: Optional[str] = None


class AccionRRHHEntrada(BaseModel):
    accion: str  # "confirmar" | "rechazar"

    id_actor: str

    comentario: Optional[str] = None
