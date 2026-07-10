import uuid

from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database.database import Base


def gen_id() -> str:
    return uuid.uuid4().hex


class Empleado(Base):
    __tablename__ = "empleados"

    id = Column(String, primary_key=True, index=True, default=gen_id)
    nombre = Column(String, nullable=False)
    rol = Column(String(8), nullable=False)
    id_jefe = Column(String, ForeignKey("empleados.id"))
    dias_disponibles = Column(Float, nullable=False)
    fecha_creacion = Column(DateTime)

    jefe = relationship("Empleado", remote_side=[id], backref="subordinados")

    solicitudes = relationship("SolicitudVacaciones", back_populates="empleado")
