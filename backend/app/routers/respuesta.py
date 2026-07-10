from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database.database import get_db
from app.models import SolicitudVacaciones, Empleado, EstadoSolicitud
from app.schemas import (
    SolicitudSalida,
    CrearSolicitudEntrada,
    AccionJefeEntrada,
    AccionRRHHEntrada,
)
from app.dias_habiles import contar_dias_habiles
from app.estados import (
    crear_solicitud,
    aprobar_jefe,
    rechazar_jefe,
    confirmar_rrhh,
    rechazar_rrhh,
    ErrorTransicionInvalida,
    ErrorNoEncontrado,
)
from app.componente_ai import generar_resumen, DatosResumen

router = APIRouter(prefix="/api/solicitudes", tags=["Solicitudes"])


def agregar_relaciones(db: Session, consulta):
    return consulta.options(
        joinedload(SolicitudVacaciones.empleado),
        joinedload(SolicitudVacaciones.historial),
    )


@router.get("", response_model=List[SolicitudSalida])
def listar_solicitudes(
    rol: str = Query(..., description="EMPLEADO, JEFE o RRHH"),
    id_empleado: Optional[str] = Query(None),
    id_jefe: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Cada rol visualiza únicamente las solicitudes que le corresponden.
    """

    consulta = agregar_relaciones(db, db.query(SolicitudVacaciones))

    if rol == "EMPLEADO":

        if not id_empleado:
            raise HTTPException(status_code=400, detail="id_empleado es obligatorio")

        consulta = consulta.filter(SolicitudVacaciones.id_empleado == id_empleado)

    elif rol == "JEFE":

        if not id_jefe:
            raise HTTPException(status_code=400, detail="id_jefe es obligatorio")

        consulta = consulta.join(
            Empleado, SolicitudVacaciones.id_empleado == Empleado.id
        ).filter(Empleado.id_jefe == id_jefe)

    elif rol == "RRHH":

        consulta = consulta.filter(
            SolicitudVacaciones.estado.in_(
                [
                    EstadoSolicitud.PENDIENTE_RRHH,
                    EstadoSolicitud.CONFIRMADA_RRHH,
                    EstadoSolicitud.RECHAZADA_RRHH,
                ]
            )
        )

    else:

        raise HTTPException(
            status_code=400, detail="El rol debe ser EMPLEADO, JEFE o RRHH"
        )

    return consulta.order_by(SolicitudVacaciones.fecha_creacion.desc()).all()


@router.post("", response_model=SolicitudSalida, status_code=201)
def crear_solicitud_vacaciones(
    datos: CrearSolicitudEntrada,
    db: Session = Depends(get_db),
):

    if datos.fecha_fin < datos.fecha_inicio:

        raise HTTPException(
            status_code=400,
            detail="La fecha final no puede ser menor que la fecha inicial.",
        )

    dias_habiles = contar_dias_habiles(datos.fecha_inicio, datos.fecha_fin)

    try:

        solicitud = crear_solicitud(
            db=db,
            id_empleado=datos.id_empleado,
            fecha_inicio=datos.fecha_inicio,
            fecha_fin=datos.fecha_fin,
            tipo=datos.tipo,
            motivo=datos.motivo,
            dias_habiles=dias_habiles,
        )

    except ErrorNoEncontrado as e:

        raise HTTPException(status_code=404, detail=str(e))

    except ValueError as e:

        raise HTTPException(status_code=400, detail=str(e))

    return solicitud


@router.post("/{id_solicitud}/accion-jefe", response_model=SolicitudSalida)
def accion_jefe(
    id_solicitud: str,
    datos: AccionJefeEntrada,
    db: Session = Depends(get_db),
):

    if datos.accion == "rechazar" and not datos.comentario:

        raise HTTPException(
            status_code=400, detail="Debe ingresar un comentario para rechazar."
        )

    try:

        if datos.accion == "aprobar":

            return aprobar_jefe(
                db,
                id_solicitud,
                datos.id_actor,
                datos.comentario,
            )

        elif datos.accion == "rechazar":

            return rechazar_jefe(
                db,
                id_solicitud,
                datos.id_actor,
                datos.comentario,
            )

        raise HTTPException(
            status_code=400, detail='La acción debe ser "aprobar" o "rechazar".'
        )

    except ErrorTransicionInvalida as e:

        raise HTTPException(status_code=409, detail=str(e))

    except ErrorNoEncontrado as e:

        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{id_solicitud}/accion-rrhh", response_model=SolicitudSalida)
def accion_rrhh(
    id_solicitud: str,
    datos: AccionRRHHEntrada,
    db: Session = Depends(get_db),
):

    if datos.accion == "rechazar" and not datos.comentario:

        raise HTTPException(
            status_code=400, detail="Debe ingresar un comentario para rechazar."
        )

    try:

        if datos.accion == "confirmar":

            return confirmar_rrhh(
                db,
                id_solicitud,
                datos.id_actor,
                datos.comentario,
            )

        elif datos.accion == "rechazar":

            return rechazar_rrhh(
                db,
                id_solicitud,
                datos.id_actor,
                datos.comentario,
            )

        raise HTTPException(
            status_code=400, detail='La acción debe ser "confirmar" o "rechazar".'
        )

    except ErrorTransicionInvalida as e:

        raise HTTPException(status_code=409, detail=str(e))

    except ErrorNoEncontrado as e:

        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{id_solicitud}/resumen")
def generar_resumen_ia(
    id_solicitud: str,
    db: Session = Depends(get_db),
):

    solicitud = db.get(SolicitudVacaciones, id_solicitud)

    if solicitud is None:

        raise HTTPException(status_code=404, detail="Solicitud no encontrada.")

    empleado = db.get(Empleado, solicitud.id_empleado)

    saldo_anterior = empleado.dias_disponibles

    if solicitud.estado == EstadoSolicitud.CONFIRMADA_RRHH:
        saldo_anterior += solicitud.dias_habiles

    datos = DatosResumen(
        nombre_empleado=empleado.nombre,
        fecha_inicio=solicitud.fecha_inicio,
        fecha_fin=solicitud.fecha_fin,
        dias_habiles=solicitud.dias_habiles,
        saldo_antes_solicitud=saldo_anterior,
        tipo=solicitud.tipo.value,
        motivo=solicitud.motivo,
    )

    resumen, origen = generar_resumen(datos)

    solicitud.resumen_ia = resumen

    db.commit()

    return {
        "resumen": resumen,
        "origen": origen,
    }
