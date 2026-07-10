from datetime import date, datetime

from app.database.database import SessionLocal, Base, engine
from app.models import (
    Empleado,
    SolicitudVacaciones,
    HistorialEstado,
    Rol,
    TipoSolicitud,
    EstadoSolicitud,
)
from app.dias_habiles import contar_dias_habiles


def main():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    db.query(HistorialEstado).delete()
    db.query(SolicitudVacaciones).delete()
    db.query(Empleado).delete()
    db.commit()

    rrhh = Empleado(nombre="Marcela Ríos (RRHH)", rol=Rol.RRHH, dias_disponibles=15)

    jefe1 = Empleado(nombre="Andrés Gómez (Jefe)", rol=Rol.JEFE, dias_disponibles=15)

    jefe2 = Empleado(nombre="Laura Pérez (Jefe)", rol=Rol.JEFE, dias_disponibles=15)

    db.add_all([rrhh, jefe1, jefe2])
    db.flush()

    juan = Empleado(
        nombre="Juan Torres", rol=Rol.EMPLEADO, id_jefe=jefe1.id, dias_disponibles=15
    )

    camila = Empleado(
        nombre="Camila Ruiz", rol=Rol.EMPLEADO, id_jefe=jefe1.id, dias_disponibles=10
    )

    felipe = Empleado(
        nombre="Felipe Cárdenas",
        rol=Rol.EMPLEADO,
        id_jefe=jefe2.id,
        dias_disponibles=15,
    )

    db.add_all([juan, camila, felipe])
    db.flush()

    fecha_inicio = date(2026, 8, 10)
    fecha_fin = date(2026, 8, 14)

    solicitud1 = SolicitudVacaciones(
        id_empleado=juan.id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        tipo=TipoSolicitud.VACACIONES,
        motivo="Viaje familiar",
        dias_habiles=contar_dias_habiles(fecha_inicio, fecha_fin),
        estado=EstadoSolicitud.PENDIENTE_JEFE,
    )

    db.add(solicitud1)
    db.flush()

    db.add(
        HistorialEstado(
            id_solicitud=solicitud1.id,
            estado_anterior=None,
            estado_nuevo=EstadoSolicitud.PENDIENTE_JEFE.value,
            id_actor=juan.id,
            rol_actor=Rol.EMPLEADO,
            comentario="Solicitud creada",
        )
    )

    fecha_inicio = date(2026, 7, 20)
    fecha_fin = date(2026, 7, 24)

    solicitud2 = SolicitudVacaciones(
        id_empleado=camila.id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        tipo=TipoSolicitud.VACACIONES,
        motivo="Descanso",
        dias_habiles=contar_dias_habiles(fecha_inicio, fecha_fin),
        estado=EstadoSolicitud.PENDIENTE_RRHH,
        comentario_jefe="Sin inconveniente, no se cruza con entregas.",
    )

    db.add(solicitud2)
    db.flush()

    db.add_all(
        [
            HistorialEstado(
                id_solicitud=solicitud2.id,
                estado_anterior=None,
                estado_nuevo=EstadoSolicitud.PENDIENTE_JEFE.value,
                id_actor=camila.id,
                rol_actor=Rol.EMPLEADO,
                comentario="Solicitud creada",
            ),
            HistorialEstado(
                id_solicitud=solicitud2.id,
                estado_anterior=EstadoSolicitud.PENDIENTE_JEFE.value,
                estado_nuevo=EstadoSolicitud.PENDIENTE_RRHH.value,
                id_actor=jefe1.id,
                rol_actor=Rol.JEFE,
                comentario="Sin inconveniente, no se cruza con entregas.",
            ),
        ]
    )

    fecha_inicio = date(2026, 6, 1)
    fecha_fin = date(2026, 6, 3)

    dias = contar_dias_habiles(fecha_inicio, fecha_fin)

    solicitud3 = SolicitudVacaciones(
        id_empleado=felipe.id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        tipo=TipoSolicitud.PERMISO,
        motivo="Trámite personal",
        dias_habiles=dias,
        estado=EstadoSolicitud.CONFIRMADA_RRHH,
        comentario_jefe="Aprobado.",
        comentario_rrhh="Confirmado, saldo suficiente.",
    )

    db.add(solicitud3)

    felipe.dias_disponibles -= dias

    db.flush()

    db.add_all(
        [
            HistorialEstado(
                id_solicitud=solicitud3.id,
                estado_anterior=None,
                estado_nuevo=EstadoSolicitud.PENDIENTE_JEFE.value,
                id_actor=felipe.id,
                rol_actor=Rol.EMPLEADO,
                comentario="Solicitud creada",
            ),
            HistorialEstado(
                id_solicitud=solicitud3.id,
                estado_anterior=EstadoSolicitud.PENDIENTE_JEFE.value,
                estado_nuevo=EstadoSolicitud.PENDIENTE_RRHH.value,
                id_actor=jefe2.id,
                rol_actor=Rol.JEFE,
                comentario="Aprobado.",
            ),
            HistorialEstado(
                id_solicitud=solicitud3.id,
                estado_anterior=EstadoSolicitud.PENDIENTE_RRHH.value,
                estado_nuevo=EstadoSolicitud.CONFIRMADA_RRHH.value,
                id_actor=rrhh.id,
                rol_actor=Rol.RRHH,
                comentario="Confirmado, saldo suficiente.",
            ),
        ]
    )

    db.commit()

    print("\nDatos de prueba creados correctamente\n")

    print(f"RRHH      : {rrhh.nombre} (ID: {rrhh.id})")
    print(f"Jefe      : {jefe1.nombre} (ID: {jefe1.id})")
    print(f"Jefe      : {jefe2.nombre} (ID: {jefe2.id})")
    print(f"Empleado  : {juan.nombre} (ID: {juan.id})")
    print(f"Empleado  : {camila.nombre} (ID: {camila.id})")
    print(f"Empleado  : {felipe.nombre} (ID: {felipe.id})")

    db.close()


if __name__ == "__main__":
    main()
