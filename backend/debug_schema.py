from app.database.database import SessionLocal
from app.models import SolicitudVacaciones
from app.routers.respuesta import agregar_relaciones
from app.schemas import SolicitudSalida

db = SessionLocal()
try:
    q = agregar_relaciones(db, db.query(SolicitudVacaciones))
    q = q.filter(SolicitudVacaciones.id_empleado == "bc9056c29b7e4addbae2bc88ab2bc27a")
    s = q.first()
    print("SOLICITUD", s)
    print("EMPLEADO", s.empleado)
    print("HISTORIAL", s.historial)
    print(SolicitudSalida.model_validate(s))
except Exception as e:
    import traceback

    traceback.print_exc()
finally:
    db.close()
