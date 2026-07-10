from datetime import datetime
from typing import Optional, Tuple, Dict

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import (
    SolicitudVacaciones,
    Empleado,
    HistorialEstado,
    EstadoSolicitud,
    Rol,
)


class ErrorTransicionInvalida(Exception):
    def __init__(self, accion: str, estado_actual: str, estado_esperado: str):
        super().__init__(
            f'No se puede ejecutar la acción "{accion}" porque la solicitud '
            f'se encuentra en estado "{estado_actual}" y se esperaba '
            f'"{estado_esperado}". Es posible que ya haya sido procesada '
            f"por otro usuario."
        )


class ErrorNoEncontrado(Exception):
    def __init__(self, id_solicitud: str):
        super().__init__(f'No existe la solicitud con el id "{id_solicitud}".')


TRANSICIONES: Dict[str, Tuple[EstadoSolicitud, EstadoSolicitud]] = {
    "APROBAR_JEFE": (
        EstadoSolicitud.PENDIENTE_JEFE,
        EstadoSolicitud.PENDIENTE_RRHH,
    ),
    "RECHAZAR_JEFE": (
        EstadoSolicitud.PENDIENTE_JEFE,
        EstadoSolicitud.RECHAZADA_JEFE,
    ),
    "CONFIRMAR_RRHH": (
        EstadoSolicitud.PENDIENTE_RRHH,
        EstadoSolicitud.CONFIRMADA_RRHH,
    ),
    "RECHAZAR_RRHH": (
        EstadoSolicitud.PENDIENTE_RRHH,
        EstadoSolicitud.RECHAZADA_RRHH,
    ),
}


def aplicar_transicion(
    db: Session,
    id_solicitud: str,
    accion: str,
    id_actor: str,
    rol_actor: Rol,
    comentario: Optional[str] = None,
) -> SolicitudVacaciones:
    estado_anterior, estado_nuevo = TRANSICIONES[accion]
    campos_extra = {}
    fecha_actual = datetime.utcnow()
    if rol_actor == Rol.JEFE:
        campos_extra = {
            "comentario_jefe": comentario,
            "fecha_aprobacion_jefe": fecha_actual,
        }
    else:
        campos_extra = {
            "comentario_rrhh": comentario,
            "fecha_aprobacion_rrhh": fecha_actual,
        }

    sentencia = (
        update(SolicitudVacaciones)
        .where(
            SolicitudVacaciones.id == id_solicitud,
            SolicitudVacaciones.estado == estado_anterior,
        )
        .values(
            estado=estado_nuevo,
            **campos_extra,
        )
    )
    resultado = db.execute(sentencia)

    if resultado.rowcount == 0:
        solicitud = db.get(
            SolicitudVacaciones,
            id_solicitud,
        )

        if solicitud is None:
            db.rollback()
            raise ErrorNoEncontrado(id_solicitud)

        db.rollback()

        raise ErrorTransicionInvalida(
            accion,
            solicitud.estado.value,
            estado_anterior.value,
        )

    if accion == "CONFIRMAR_RRHH":
        solicitud = db.get(
            SolicitudVacaciones,
            id_solicitud,
        )

        sentencia_empleado = (
            update(Empleado)
            .where(Empleado.id == solicitud.id_empleado)
            .values(dias_disponibles=Empleado.dias_disponibles - solicitud.dias_habiles)
        )

        db.execute(sentencia_empleado)

    db.add(
        HistorialEstado(
            id_solicitud=id_solicitud,
            estado_anterior=estado_anterior.value,
            estado_nuevo=estado_nuevo.value,
            id_actor=id_actor,
            rol_actor=rol_actor,
            comentario=comentario,
        )
    )

    db.commit()

    solicitud = db.get(
        SolicitudVacaciones,
        id_solicitud,
    )

    db.refresh(solicitud)

    return solicitud


def aprobar_jefe(
    db: Session,
    id_solicitud: str,
    id_actor: str,
    comentario: Optional[str] = None,
):
    return aplicar_transicion(
        db,
        id_solicitud,
        "APROBAR_JEFE",
        id_actor,
        Rol.JEFE,
        comentario,
    )


def rechazar_jefe(
    db: Session,
    id_solicitud: str,
    id_actor: str,
    comentario: Optional[str] = None,
):
    return aplicar_transicion(
        db,
        id_solicitud,
        "RECHAZAR_JEFE",
        id_actor,
        Rol.JEFE,
        comentario,
    )


def confirmar_rrhh(
    db: Session,
    id_solicitud: str,
    id_actor: str,
    comentario: Optional[str] = None,
):
    return aplicar_transicion(
        db,
        id_solicitud,
        "CONFIRMAR_RRHH",
        id_actor,
        Rol.RRHH,
        comentario,
    )


def rechazar_rrhh(
    db: Session,
    id_solicitud: str,
    id_actor: str,
    comentario: Optional[str] = None,
):
    return aplicar_transicion(
        db,
        id_solicitud,
        "RECHAZAR_RRHH",
        id_actor,
        Rol.RRHH,
        comentario,
    )


def crear_solicitud(
    db: Session,
    id_empleado: str,
    fecha_inicio,
    fecha_fin,
    tipo,
    motivo: Optional[str],
    dias_habiles: int,
) -> SolicitudVacaciones:
    if dias_habiles <= 0:
        raise ValueError("El rango de fechas no contiene días hábiles.")
    empleado = db.get(
        Empleado,
        id_empleado,
    )
    if empleado is None:
        raise ErrorNoEncontrado(id_empleado)

    if dias_habiles > empleado.dias_disponibles:
        raise ValueError(
            f"El empleado solo dispone de "
            f"{empleado.dias_disponibles} días "
            f"y está solicitando {dias_habiles}."
        )

    solicitud = SolicitudVacaciones(
        id_empleado=id_empleado,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        tipo=tipo,
        motivo=motivo,
        dias_habiles=dias_habiles,
        estado=EstadoSolicitud.PENDIENTE_JEFE,
    )

    db.add(solicitud)

    db.flush()

    db.add(
        HistorialEstado(
            id_solicitud=solicitud.id,
            estado_anterior=None,
            estado_nuevo=EstadoSolicitud.PENDIENTE_JEFE.value,
            id_actor=id_empleado,
            rol_actor=Rol.EMPLEADO,
            comentario="Solicitud creada.",
        )
    )

    db.commit()
    db.refresh(solicitud)
    return solicitud
