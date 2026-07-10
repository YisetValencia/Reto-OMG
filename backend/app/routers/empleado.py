from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models import Empleado
from app.schemas import EmpleadoSalida

router = APIRouter(prefix="/api/empleados", tags=["Empleados"])


@router.get("", response_model=List[EmpleadoSalida])
def listar_empleados(db: Session = Depends(get_db)):
    return db.query(Empleado).order_by(Empleado.nombre).all()
