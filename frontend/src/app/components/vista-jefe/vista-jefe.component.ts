import { Component, Input, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ApiService } from '../../services/api.service';
import { Empleado } from '../../models/empleado.model';
import { SolicitudVacaciones } from '../../models/request.model';
import { InsigniaEstadoComponent } from '../insignia-estado/insignia-estado.component';

@Component({
  selector: 'app-vista-jefe',
  standalone: true,
  imports: [CommonModule, FormsModule, InsigniaEstadoComponent],
  template: `
    <h5>Solicitudes de mi equipo</h5>
    <div *ngIf="cargando" class="text-center py-3">
      <div class="spinner-border text-primary" role="status"></div>
    </div>
    <div *ngIf="!cargando && respuestas.length === 0" class="text-muted">No hay solicitudes de tu equipo.</div>

    <div class="card shadow-sm mb-3" *ngFor="let r of respuestas">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <strong>{{ r.empleado.nombre }}</strong>
            <div class="small text-muted">
              {{ r.fecha_inicio }} → {{ r.fecha_fin }} · {{ r.tipo }} · {{ r.dias_trabajo }} día(s)
            </div>
          </div>
          <app-insignia-estado [estado]="r.estado"></app-insignia-estado>
        </div>
        <p class="small mt-2 mb-2" *ngIf="r.razon"><em>Motivo:</em> {{ r.razon }}</p>

        <div *ngIf="r.estado === 'PENDIENTE_JEFE'">
          <div class="mb-2">
            <textarea
              class="form-control form-control-sm"
              rows="2"
              placeholder="Comentario (obligatorio si rechaza)"
              [(ngModel)]="comentarios[r.id]"
              name="comentario-{{ r.id }}"
            ></textarea>
          </div>
          <div class="alert alert-danger py-1 small" *ngIf="errores[r.id]">{{ errores[r.id] }}</div>
          <div class="d-flex gap-2">
            <button class="btn btn-success btn-sm" (click)="act(r, 'aprobar')" [disabled]="funcionando[r.id]">
              Aprobar
            </button>
            <button class="btn btn-outline-danger btn-sm" (click)="act(r, 'rechazar')" [disabled]="funcionando[r.id]">
              Rechazar
            </button>
          </div>
        </div>

        <p class="small mb-0 text-muted" *ngIf="r.estado !== 'PENDIENTE_JEFE'">
          Ya procesada. {{ r.comentario_jefe ? 'Tu comentario: ' + r.comentario_jefe : '' }}
        </p>
      </div>
    </div>
  `,
})
export class VistaJefeComponent implements OnInit {
  @Input({ required: true }) empleado!: Empleado;

  respuestas: SolicitudVacaciones[] = [];
  cargando = true;
  comentarios: Record<string, string> = {};
  errores: Record<string, string> = {};
  funcionando: Record<string, boolean> = {};

  constructor(private api: ApiService) {}

  ngOnInit(): void {
    this.load();
  }

  load() {
    this.cargando = true;
    this.api.listaSolicitudes('JEFE', undefined, this.empleado.id).subscribe({
      next: (data) => {
        this.respuestas = data;
        this.cargando = false;
      },
      error: () => (this.cargando = false),
    });
  }

  act(request: SolicitudVacaciones, action: 'aprobar' | 'rechazar') {
    this.errores[request.id] = '';
    const comment = this.comentarios[request.id];

    if (action === 'rechazar' && !comment) {
      this.errores[request.id] = 'El comentario es obligatorio para rechazar.';
      return;
    }

    this.funcionando[request.id] = true;
    this.api.jefeAction(request.id, action, this.empleado.id, comment).subscribe({
      next: () => {
        this.funcionando[request.id] = false;
        this.load();
      },
      error: (err) => {
        this.funcionando[request.id] = false;
        this.errores[request.id] = err?.message ?? 'No se pudo procesar la acción.';
        this.load();
      },
    });
  }
}