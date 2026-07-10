import { Component, Input, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { Empleado } from '../../models/empleado.model';
import { SolicitudVacaciones } from '../../models/request.model';
import { InsigniaEstadoComponent } from '../insignia-estado/insignia-estado.component';

@Component({
  selector: 'app-vista-rrhh',
  standalone: true,
  imports: [CommonModule, FormsModule, InsigniaEstadoComponent],
  template: `
    <h5>Control de RRHH</h5>
    <div *ngIf="cargando" class="text-center py-3">
      <div class="spinner-border text-primary" role="status"></div>
    </div>
    <div *ngIf="!cargando && respuestas.length === 0" class="text-muted">No hay solicitudes aprobadas por jefes todavía.</div>

    <div class="card shadow-sm mb-3" *ngFor="let r of respuestas">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <strong>{{ r.empleado.nombre }}</strong>
            <div class="small text-muted">
              {{ r.fecha_inicio }} → {{ r.fecha_fin }} · {{ r.tipo }} · {{ r.dias_trabajo }} día(s) ·
              saldo actual: {{ r.empleado.dias_disponibles }} días
            </div>
          </div>
          <app-insignia-estado [estado]="r.estado"></app-insignia-estado>
        </div>

        <p class="small mt-2 mb-1" *ngIf="r.comentario_jefe"><strong>Comentario del jefe:</strong> {{ r.comentario_jefe }}</p>

        <div class="alert alert-secondary py-2 small mt-2" *ngIf="resumenes[r.id]">
          <strong>Resumen{{ fuenteResumen[r.id] === 'ai' ? ' (IA)' : ' (automático)' }}:</strong>
          {{ resumenes[r.id] }}
        </div>
        <button
          class="btn btn-outline-secondary btn-sm mb-2"
          *ngIf="!resumenes[r.id]"
          (click)="loadSummary(r)"
          [disabled]="cargandoResumen[r.id]"
        >
          <span *ngIf="cargandoResumen[r.id]" class="spinner-border spinner-border-sm me-1"></span>
          Generar resumen
        </button>

        <div *ngIf="r.estado === 'PENDIENTE_RH'">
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
            <button class="btn btn-success btn-sm" (click)="act(r, 'confirm')" [disabled]="funcionando[r.id]">
              Confirmar
            </button>
            <button class="btn btn-outline-danger btn-sm" (click)="act(r, 'reject')" [disabled]="funcionando[r.id]">
              Rechazar
            </button>
          </div>
        </div>

        <p class="small mb-0 text-muted" *ngIf="r.estado !== 'PENDIENTE_RH'">
          Ya procesada. {{ r.comentario_rrhh ? 'Comentario RRHH: ' + r.comentario_rrhh : '' }}
        </p>
      </div>
    </div>
  `,
})
export class VistaRrhhComponent implements OnInit {
  @Input({ required: true }) empleado!: Empleado;

  respuestas: SolicitudVacaciones[] = [];
  cargando = true;
  comentarios: Record<string, string> = {};
  errores: Record<string, string> = {};
  funcionando: Record<string, boolean> = {};
  resumenes: Record<string, string> = {};
  fuenteResumen: Record<string, 'ai' | 'template'> = {};
  cargandoResumen: Record<string, boolean> = {};

  constructor(private api: ApiService) {}

  ngOnInit(): void {
    this.load();
  }

  load() {
    this.cargando = true;
    this.api.listaSolicitudes('RRHH').subscribe({
      next: (data) => {
        this.respuestas = data;
        this.cargando = false;
      },
      error: () => (this.cargando = false),
    });
  }

  loadSummary(pedido: SolicitudVacaciones) {
    this.cargandoResumen[pedido.id] = true;
    this.api.getAiSummary(pedido.id).subscribe({
      next: (res) => {
        this.resumenes[pedido.id] = res.summary;
        this.fuenteResumen[pedido.id] = res.source;
        this.cargandoResumen[pedido.id] = false;
      },
      error: () => {
        this.cargandoResumen[pedido.id] = false;
      },
    });
  }

  act(request: SolicitudVacaciones, action: 'confirm' | 'reject') {
    this.errores[request.id] = '';
    const comment = this.comentarios[request.id];

    if (action === 'reject' && !comment) {
      this.errores[request.id] = 'El comentario es obligatorio para rechazar.';
      return;
    }

    this.funcionando[request.id] = true;
    this.api.rrhhAction(request.id, action === 'confirm' ? 'confirmar' : 'rechazar', this.empleado.id, comment).subscribe({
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