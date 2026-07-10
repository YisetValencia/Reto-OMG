import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';

import { Empleado } from './models/empleado.model';
import { SelectorRolComponent } from './components/selector-rol/selector-rol.component';
import { VistaEmpleadoComponent } from './components/vista-empleado/vista-empleado.component';
import { VistaJefeComponent } from './components/vista-jefe/vista-jefe.component';
import { VistaRrhhComponent } from './components/vista-rrhh/vista-rrhh.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, SelectorRolComponent, VistaEmpleadoComponent, VistaJefeComponent, VistaRrhhComponent],
  template: `
    <header class="app-header py-3 mb-4 shadow-sm bg-primary text-white">
      <div class="container d-flex justify-content-between align-items-center">
        <div>
          <h4 class="mb-0">Solicitud de Vacaciones</h4>
          <small class="opacity-75">Empleado → Jefe → RRHH</small>
        </div>
        <div *ngIf="empleadoActivo">
          <span class="me-2">{{ empleadoActivo.nombre }}</span>
          <button class="btn btn-sm btn-light" (click)="salir()">Cambiar usuario</button>
        </div>
      </div>
    </header>

    <main class="container pb-5">
      <app-selector-rol *ngIf="!empleadoActivo" (selected)="onSeleccionado($event)"></app-selector-rol>

      <ng-container *ngIf="empleadoActivo">
        <app-vista-empleado *ngIf="empleadoActivo.rol === 'EMPLEADO'" [empleado]="empleadoActivo"></app-vista-empleado>
        <app-vista-jefe *ngIf="empleadoActivo.rol === 'JEFE'" [empleado]="empleadoActivo"></app-vista-jefe>
        <app-vista-rrhh *ngIf="empleadoActivo.rol === 'RRHH'" [empleado]="empleadoActivo"></app-vista-rrhh>
      </ng-container>
    </main>
  `,
})
export class App {
  empleadoActivo: Empleado | null = null;

  onSeleccionado(empleado: Empleado) {
    this.empleadoActivo = empleado;
  }

  salir() {
    this.empleadoActivo = null;
  }
}