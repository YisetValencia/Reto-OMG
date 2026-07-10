import { Component, Input, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ApiService } from '../../services/api.service';
import { Empleado } from '../../models/empleado.model';
import { SolicitudVacaciones, TipoSolicitud } from '../../models/request.model';
import { InsigniaEstadoComponent } from '../insignia-estado/insignia-estado.component';

@Component({
  selector: 'app-vista-empleado',
  standalone: true,
  imports: [CommonModule, FormsModule, InsigniaEstadoComponent],
  template: `
    <div class="row g-4">
      <div class="col-lg-5">
        <div class="card shadow-sm">
          <div class="card-body">
            <h5 class="card-title">Nueva solicitud</h5>
            <p class="small text-muted">Saldo disponible: <strong>{{ empleado.dias_disponibles }}</strong> días hábiles</p>

            <form (ngSubmit)="submit()">
              <div class="mb-2">
                <label class="form-label small">Tipo</label>
                <select class="form-select" [(ngModel)]="form.tipo" name="tipo">
                  <option value="VACACIONES">Vacaciones</option>
                  <option value="PERMISO">Permiso</option>
                  <option value="OTRO">Otro</option>
                </select>
              </div>
              <div class="row">
                <div class="col-6 mb-2">
                  <label class="form-label small">Fecha inicio</label>
                  <input type="date" class="form-control" [(ngModel)]="form.fecha_inicio" name="fecha_inicio" required />
                </div>
                <div class="col-6 mb-2">
                  <label class="form-label small">Fecha fin</label>
                  <input type="date" class="form-control" [(ngModel)]="form.fecha_fin" name="fecha_fin" required />
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label small">Motivo (opcional)</label>
                <textarea class="form-control" rows="2" [(ngModel)]="form.razon" name="razon"></textarea>
              </div>

              <div class="alert alert-danger py-2 small" *ngIf="error">{{ error }}</div>
              <div class="alert alert-success py-2 small" *ngIf="mensajeExitoso">{{ mensajeExitoso }}</div>

              <button class="btn btn-primary w-100" type="submit" [disabled]="enviando">
                <span *ngIf="enviando" class="spinner-border spinner-border-sm me-1"></span>
                Enviar solicitud
              </button>
            </form>
          </div>
        </div>
      </div>

      <div class="col-lg-7">
        <h5>Mis solicitudes</h5>
        <div *ngIf="cargando" class="text-center py-3">
          <div class="spinner-border text-primary" role="status"></div>
        </div>
        <div *ngIf="!cargando && respuestas.length === 0" class="text-muted">Todavía no tienes solicitudes.</div>

        <div class="card shadow-sm mb-3" *ngFor="let r of respuestas">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <strong>{{ r.fecha_inicio }} → {{ r.fecha_fin }}</strong>
                <div class="small text-muted">{{ r.tipo }} · {{ r.dias_trabajo }} día(s) hábil(es)</div>
              </div>
              <app-insignia-estado [estado]="r.estado"></app-insignia-estado>
            </div>
            <p class="small mt-2 mb-1" *ngIf="r.razon"><em>Motivo:</em> {{ r.razon }}</p>
            <p class="small mb-1" *ngIf="r.comentario_jefe"><strong>Jefe:</strong> {{ r.comentario_jefe }}</p>
            <p class="small mb-0" *ngIf="r.comentario_rrhh"><strong>RRHH:</strong> {{ r.comentario_rrhh }}</p>
          </div>
        </div>
      </div>
    </div>
  `,
})
export class VistaEmpleadoComponent implements OnInit {
  @Input({ required: true }) empleado!: Empleado;

  respuestas: SolicitudVacaciones[] = [];
  cargando = true;
  enviando = false;
  error = '';
  mensajeExitoso = '';

  form: { tipo: TipoSolicitud; fecha_inicio: string; fecha_fin: string; razon: string } = {
    tipo: 'VACACIONES',
    fecha_inicio: '',
    fecha_fin: '',
    razon: '',
  };

  constructor(private api: ApiService) {}

  ngOnInit(): void {
    this.load();
  }

  load() {
    this.cargando = true;
    this.api.listaSolicitudes('EMPLEADO', this.empleado.id).subscribe({
      next: (data) => {
        this.respuestas = data;
        this.cargando = false;
      },
      error: () => (this.cargando = false),
    });
  }

  submit() {
    this.error = '';
    this.mensajeExitoso = '';

    if (!this.form.fecha_inicio || !this.form.fecha_fin) {
      this.error = 'Debes indicar fecha de inicio y fin.';
      return;
    }

    this.enviando = true;
    this.api
      .CrearSolicitud({
        empleado_id: this.empleado.id,
        fecha_inicio: this.form.fecha_inicio,
        fecha_fin: this.form.fecha_fin,
        tipo: this.form.tipo,
        razon: this.form.razon || undefined,
      })
      .subscribe({
        next: () => {
          this.enviando = false;
          this.mensajeExitoso = 'Solicitud enviada. Queda pendiente de aprobación del jefe.';
          this.form = { tipo: 'VACACIONES', fecha_inicio: '', fecha_fin: '', razon: '' };
          this.load();
        },
        error: (err) => {
          this.enviando = false;
          this.error = err?.message ?? 'No se pudo crear la solicitud.';
        },
      });
  }
}