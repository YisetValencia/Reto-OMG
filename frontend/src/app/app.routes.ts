import { Routes } from '@angular/router';
import { VistaEmpleadoComponent } from './components/vista-empleado/vista-empleado.component';
import { VistaRrhhComponent } from './components/vista-rrhh/vista-rrhh.component';
import { VistaJefeComponent } from './components/vista-jefe/vista-jefe.component';

export const routes: Routes = [
  { path: 'empleado', component: VistaEmpleadoComponent },
  { path: 'rrhh', component: VistaRrhhComponent },
  { path: 'jefe', component: VistaJefeComponent }
];