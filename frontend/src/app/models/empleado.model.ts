export type Rol = 'EMPLEADO' | 'JEFE' | 'RRHH';

export interface Empleado {
  id: string;
  nombre: string;
  rol: Rol;
  id_jefe: string | null;
  dias_disponibles: number;
}
