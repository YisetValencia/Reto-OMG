import { Component, EventEmitter, OnInit, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api.service';
import { Empleado, Rol } from '../../models/empleado.model';

@Component({
  selector: 'app-selector-rol',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="card shadow-sm mx-auto" style="max-width: 480px;">
      <div class="card-body">
        <h5 class="card-title mb-3">¿Quién eres?</h5>
        <p class="text-muted small">
          No hay login real (el reto lo permite): elige con qué usuario quieres actuar.
        </p>

        <div *ngIf="cargando" class="text-center py-3">
          <div class="spinner-border text-primary" role="status"></div>
        </div>

        <div *ngIf="error" class="alert alert-danger py-2 small">{{ error }}</div>

        <div *ngIf="!cargando && !error">
          <div class="list-group">
            <button
              *ngFor="let e of empleados"
              type="button"
              class="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
              (click)="select(e)"
            >
              <span>
                <strong>{{ e.nombre || 'Sin nombre' }}</strong>
                <div class="small text-muted">{{ getRolLabel(e.rol) }}</div>
              </span>
              <span class="badge text-bg-secondary">{{ e.dias_disponibles }} días</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  `,
})
export class SelectorRolComponent implements OnInit {
  @Output() selected = new EventEmitter<Empleado>();

  empleados: Empleado[] = [];
  cargando = true;
  error = '';

  constructor(private api: ApiService) {}

  ngOnInit(): void {
    this.api.listEmpleados().subscribe({
      next: (data) => {
        this.empleados = data;
        this.cargando = false;
        this.error = '';
      },
      error: (err) => {
        this.cargando = false;
        this.error = err?.message ?? 'No se pudieron cargar los usuarios.';
      },
    });
  }

  getRolLabel(rol: Rol): string {
    switch (rol) {
      case 'JEFE':
        return 'Jefe';
      case 'RRHH':
        return 'RRHH';
      default:
        return 'Empleado';
    }
  }

  select(empleado: Empleado) {
    this.selected.emit(empleado);
  }
}