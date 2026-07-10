import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { Empleado } from '../models/empleado.model';
import { CrearCargaSolicitud, SolicitudVacaciones } from '../models/request.model';

const API_BASE = 'http://localhost:8000/api';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private async requestJson<T>(path: string, init: RequestInit = {}): Promise<T> {
    const response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: {
        Accept: 'application/json',
        ...(init.headers || {}),
      },
    });

    if (!response.ok) {
      let detail = 'No se pudo completar la petición.';
      try {
        const body = await response.json();
        detail = body?.detail ?? detail;
      } catch {
        // ignore
      }
      throw new Error(detail);
    }

    return response.json() as Promise<T>;
  }

  private mapEmpleado(raw: any): Empleado {
    return {
      id: raw.id,
      nombre: raw.nombre,
      rol: this.mapRol(raw.rol),
      id_jefe: raw.id_jefe ?? null,
      dias_disponibles: raw.dias_disponibles,
    };
  }

  private mapRol(rol: string): Empleado['rol'] {
    switch (rol) {
      case 'EMPLEADO':
        return 'EMPLEADO';
      case 'JEFE':
        return 'JEFE';
      case 'RRHH':
        return 'RRHH';
      default:
        return 'EMPLEADO';
    }
  }

  private mapEstadoSolicitud(estado: string): SolicitudVacaciones['estado'] {
    switch (estado) {
      case 'PENDIENTE_JEFE':
        return 'PENDIENTE_JEFE';
      case 'RECHAZADA_JEFE':
        return 'JEFE_RECHAZADA';
      case 'PENDIENTE_RRHH':
        return 'PENDIENTE_RH';
      case 'CONFIRMADA_RRHH':
        return 'RH_CONFIRMA';
      case 'RECHAZADA_RRHH':
        return 'RH_RECHAZADA';
      default:
        return 'PENDIENTE_JEFE';
    }
  }

 private mapSolicitud(raw: any): SolicitudVacaciones {
    return {
      id: raw.id,
      empleado_id: raw.id_empleado,
      empleado: this.mapEmpleado(raw.empleado),
      fecha_inicio: raw.fecha_inicio,
      fecha_fin: raw.fecha_fin,
      tipo: raw.tipo,
      razon: raw.motivo ?? null,
      dias_trabajo: raw.dias_habiles,
      estado: this.mapEstadoSolicitud(raw.estado),
      comentario_jefe: raw.comentario_jefe ?? null,
      comentario_rrhh: raw.comentario_rrhh ?? null,
      resumen_ia: raw.resumen_ia ?? null,
      fecha_creacion: raw.fecha_creacion ?? '',
      historial: (raw.historial || []).map((item: any) => ({
        id: item.id,
        desde_estado: item.estado_anterior ?? null,
        al_estado: item.estado_nuevo,
        id_actor: item.id_actor,
        rol_actor: this.mapRol(item.rol_actor),
        comentario: item.comentario ?? null,
        creado_el: item.fecha_creacion ?? '',
      })),
    };
  }

  listEmpleados(): Observable<Empleado[]> {
    return new Observable((observer) => {
      this.requestJson<any[]>(`/empleados`)
        .then((data) => {
          observer.next(data.map((item) => this.mapEmpleado(item)));
          observer.complete();
        })
        .catch((err) => observer.error(err));
    });
  }

  listaSolicitudes(rol: 'EMPLEADO' | 'JEFE' | 'RRHH', empleadoId?: string, jefeId?: string): Observable<SolicitudVacaciones[]> {
    const rolBackend = rol === 'EMPLEADO' ? 'EMPLEADO' : rol === 'JEFE' ? 'JEFE' : 'RRHH';
    const params = new URLSearchParams({ rol: rolBackend });
    if (empleadoId) params.set('id_empleado', empleadoId);
    if (jefeId) params.set('id_jefe', jefeId);

    return new Observable((observer) => {
      this.requestJson<any[]>(`/solicitudes?${params.toString()}`)
        .then((data) => {
          observer.next(data.map((item) => this.mapSolicitud(item)));
          observer.complete();
        })
        .catch((err) => observer.error(err));
    });
  }

  CrearSolicitud(payload: CrearCargaSolicitud): Observable<SolicitudVacaciones> {
    return new Observable((observer) => {
      this.requestJson<any>(`/solicitudes`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id_empleado: payload.empleado_id,
          fecha_inicio: payload.fecha_inicio,
          fecha_fin: payload.fecha_fin,
          tipo: payload.tipo,
          motivo: payload.razon,
        }),
      })
        .then((item) => {
          observer.next(this.mapSolicitud(item));
          observer.complete();
        })
        .catch((err) => observer.error(err));
    });
  }

  jefeAction(
    requestId: string,
    action: 'aprobar' | 'rechazar',
    actorId: string,
    comment?: string
  ): Observable<SolicitudVacaciones> {
    return new Observable((observer) => {
      this.requestJson<any>(`/solicitudes/${requestId}/accion-jefe`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          accion: action === 'aprobar' ? 'aprobar' : 'rechazar',
          id_actor: actorId,
          comentario: comment,
        }),
      })
        .then((item) => {
          observer.next(this.mapSolicitud(item));
          observer.complete();
        })
        .catch((err) => observer.error(err));
    });
  }

  rrhhAction(
    requestId: string,
    action: 'confirmar' | 'rechazar',
    actorId: string,
    comment?: string
  ): Observable<SolicitudVacaciones> {
    return new Observable((observer) => {
      this.requestJson<any>(`/solicitudes/${requestId}/accion-rrhh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          accion: action === 'confirmar' ? 'confirmar' : 'rechazar',
          id_actor: actorId,
          comentario: comment,
        }),
      })
        .then((item) => {
          observer.next(this.mapSolicitud(item));
          observer.complete();
        })
        .catch((err) => observer.error(err));
    });
  }

  getAiSummary(requestId: string): Observable<{ summary: string; source: 'ai' | 'template' }> {
    return new Observable((observer) => {
      this.requestJson<any>(`/solicitudes/${requestId}/resumen`, { method: 'POST' })
        .then((res) => {
          observer.next({ summary: res.resumen, source: res.origen === 'ia' ? 'ai' : 'template' });
          observer.complete();
        })
        .catch((err) => observer.error(err));
    });
  }
}
