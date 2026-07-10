import uuid

from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.database import Base


def gen_id() -> str:
    return uuid.uuid4().hex


class SolicitudVacaciones(Base):
    __tablename__ = "solicitudes_vacaciones"

    id = Column(String, primary_key=True, index=True, default=gen_id)

    id_empleado = Column(String, ForeignKey("empleados.id"), nullable=False)

    fecha_inicio = Column(DateTime)
    fecha_fin = Column(DateTime)

    tipo = Column(String(20))
    motivo = Column(Text)

    dias_habiles = Column(Integer)

    estado = Column(String(30))

    comentario_jefe = Column(Text)
    comentario_rrhh = Column(Text)

    fecha_creacion = Column(DateTime)
    fecha_actualizacion = Column(DateTime)

    empleado = relationship("Empleado", back_populates="solicitudes")

    historial = relationship("HistorialEstado", back_populates="solicitud")
