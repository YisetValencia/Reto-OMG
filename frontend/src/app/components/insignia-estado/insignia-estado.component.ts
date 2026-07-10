import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { EstadoSolicitud } from '../../models/request.model';

@Component({
  selector: 'app-insignia-estado',
  standalone: true,
  imports: [CommonModule],
  template: `<span class="badge rounded-pill" [ngClass]="badgeClass">{{ label }}</span>`,
})
export class InsigniaEstadoComponent {
  @Input({ required: true }) estado!: EstadoSolicitud;

  private readonly labels: Record<EstadoSolicitud, string> = {
    PENDIENTE_JEFE: 'Pendiente jefe',
    JEFE_RECHAZADA: 'Rechazada por jefe',
    PENDIENTE_RH: 'Pendiente RRHH',
    RH_CONFIRMA: 'Confirmada por RRHH',
    RH_RECHAZADA: 'Rechazada por RRHH',
  };

  private readonly classes: Record<EstadoSolicitud, string> = {
    PENDIENTE_JEFE: 'text-bg-warning',
    JEFE_RECHAZADA: 'text-bg-danger',
    PENDIENTE_RH: 'text-bg-info',
    RH_CONFIRMA: 'text-bg-success',
    RH_RECHAZADA: 'text-bg-danger',
  };

  get label(): string {
    return this.labels[this.estado];
  }

  get badgeClass(): string {
    return this.classes[this.estado];
  }
}
