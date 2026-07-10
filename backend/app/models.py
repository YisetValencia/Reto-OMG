import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship

from app.database.database import Base


def gen_id() -> str:
    return uuid.uuid4().hex


class Rol(str, enum.Enum):
    EMPLEADO = "EMPLEADO"
    JEFE = "JEFE"
    RRHH = "RRHH"


class RequestType(str, enum.Enum):
    VACACIONES = "VACACIONES"
    PERMISO = "PERMISO"
    OTRO = "OTRO"


# Máquina de estados de una solicitud (ver app/state_machine.py para las
# transiciones válidas). El estado vive en UN SOLO campo, nunca en banderas
# sueltas, para que sea imposible representar una combinación inválida.
class EstadoSolicitud(str, enum.Enum):
    PENDIENTE_JEFE = "PENDIENTE_JEFE"
    RECHAZADA_JEFE = "RECHAZADA_JEFE"
    PENDIENTE_RRHH = "PENDIENTE_RRHH"
    CONFIRMADA_RRHH = "CONFIRMADA_RRHH"
    RECHAZADA_RRHH = "RECHAZADA_RRHH"


class Empleado(Base):
    __tablename__ = "empleados"

    id = Column(String, primary_key=True, default=gen_id)
    nombre = Column(String, nullable=False)
    rol = Column(Enum(Rol), nullable=False)
    jefe_id = Column(String, ForeignKey("empleados.id"), nullable=True)

    # Saldo de días hábiles disponibles. Solo se modifica de forma atómica
    # dentro de la transición PENDING_HR -> HR_CONFIRMED.
    balance_days = Column(Float, nullable=False, default=15)

    created_at = Column(DateTime, default=datetime.utcnow)

    empleado = relationship("Empleado", remote_side=[id], backref="reports")
    SolicitudVacaciones = relationship(
        "SolicitudVacaciones",
        back_populates="empleado",
        foreign_keys="SolicitudVacaciones.empleado_id",
    )


class SolicitudVacaciones(Base):
    __tablename__ = "solicitud_vacaciones"

    id = Column(String, primary_key=True, default=gen_id)
    empleado_id = Column(String, ForeignKey("empleados.id"), nullable=False)

    fecha_inicio = Column(DateTime, nullable=False)
    fecha_fin = Column(DateTime, nullable=False)
    tipo = Column(Enum(RequestType), nullable=False, default=RequestType.VACACIONES)
    razon = Column(Text, nullable=True)

    # Calculado SIEMPRE en el servidor (nunca confiando en el cliente).
    business_days = Column(Integer, nullable=False)

    status = Column(
        Enum(EstadoSolicitud), nullable=False, default=EstadoSolicitud.PENDIENTE_JEFE
    )

    jefe_comentario = Column(Text, nullable=True)
    jefe_acted_at = Column(DateTime, nullable=True)
    rrhh_comentario = Column(Text, nullable=True)
    rrhh_acuerda_en = Column(DateTime, nullable=True)

    # Resumen de IA, opcional: solo texto explicativo, nunca afecta status
    # ni business_days ni balance_days (ver app/ai.py).
    ai_summary: Column[str] = Column(Text, nullable=True)

    created_at: Column[datetime] = Column(DateTime, default=datetime.utcnow)
    updated_at: Column[datetime] = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    empleado = relationship(
        "Empleado", back_populates="requests", foreign_keys=[empleado_id]
    )
    history = relationship(
        "StatusHistory", back_populates="request", order_by="StatusHistory.created_at"
    )


# Bitácora inmutable de cada transición: nunca se edita ni se borra.
class StatusHistory(Base):
    __tablename__ = "status_history"

    id = Column(String, primary_key=True, default=gen_id)
    respuesta_id = Column(String, ForeignKey("solicitud_vacaciones.id"), nullable=False)
    from_status = Column(String, nullable=True)
    to_status = Column(String, nullable=False)
    actor_id = Column(String, nullable=False)
    actor_rol = Column(Enum(Rol), nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    pedido = relationship("SolicitudVacaciones", back_populates="history")
