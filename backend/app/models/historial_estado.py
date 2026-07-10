import uuid

from sqlalchemy import Column, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.database import Base


def gen_id() -> str:
    return uuid.uuid4().hex


class HistorialEstado(Base):
    __tablename__ = "historial_estados"

    id = Column(String, primary_key=True, index=True, default=gen_id)

    id_solicitud = Column(String, ForeignKey("solicitudes_vacaciones.id"))

    estado_anterior = Column(String)
    estado_nuevo = Column(String)

    id_actor = Column(String, ForeignKey("empleados.id"))

    rol_actor = Column(String)
    comentario = Column(Text)
    fecha_creacion = Column(DateTime)

    solicitud = relationship("SolicitudVacaciones", back_populates="historial")

    actor = relationship("Empleado")
