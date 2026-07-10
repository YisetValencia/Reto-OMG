import { Empleado, Rol } from './empleado.model';

export type TipoSolicitud = 'VACACIONES' | 'PERMISO' | 'OTRO';

export type EstadoSolicitud =
  | 'PENDIENTE_JEFE'
  | 'JEFE_RECHAZADA'
  | 'PENDIENTE_RH'
  | 'RH_CONFIRMA'
  | 'RH_RECHAZADA';

export interface EntradaHistorialEstado {
  id: string;
  desde_estado: string | null;
  al_estado: string;
  id_actor: string;
  rol_actor: Rol;
  comentario: string | null;
  creado_el: string;
}

export interface SolicitudVacaciones {
  id: string;
  empleado_id: string;
  empleado: Empleado;
  fecha_inicio: string;
  fecha_fin: string;
  tipo: TipoSolicitud;
  razon: string | null;
  dias_trabajo: number;
  estado: EstadoSolicitud;
  comentario_jefe: string | null;
  comentario_rrhh: string | null;
  resumen_ia: string | null;
  fecha_creacion: string;
  historial: EntradaHistorialEstado[];
}

export interface CrearCargaSolicitud {
  empleado_id: string;
  fecha_inicio: string;
  fecha_fin: string;
  tipo: TipoSolicitud;
  razon?: string;
}