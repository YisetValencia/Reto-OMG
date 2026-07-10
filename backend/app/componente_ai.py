import os

import requests
from dataclasses import dataclass
from datetime import date
from typing import Optional, Tuple

from app.dias_habiles import festivos_en_rango


@dataclass
class DatosResumen:
    nombre_empleado: str
    fecha_inicio: date
    fecha_fin: date
    dias_habiles: int
    saldo_antes_solicitud: float
    tipo: str
    motivo: Optional[str] = None


def resumen_plantilla(datos: DatosResumen) -> str:
    festivos = festivos_en_rango(datos.fecha_inicio, datos.fecha_fin)

    saldo_restante = datos.saldo_antes_solicitud - datos.dias_habiles

    partes = [
        (
            f"{datos.nombre_empleado} solicita "
            f"{datos.dias_habiles} día(s) hábil(es) de "
            f"{datos.tipo.lower()} entre "
            f"{datos.fecha_inicio.isoformat()} y "
            f"{datos.fecha_fin.isoformat()}."
        ),
        (
            f"Saldo actual: {datos.saldo_antes_solicitud} días. "
            f"Si se aprueba, quedarían "
            f"{saldo_restante} días."
        ),
    ]

    if festivos:
        partes.append(
            f"El rango incluye {len(festivos)} "
            f"festivo(s) colombiano(s): "
            f"{', '.join(festivos)}."
        )

    if saldo_restante < 0:
        partes.append("La solicitud supera el saldo disponible del empleado.")

    if datos.motivo:
        partes.append(f'Motivo indicado: "{datos.motivo}".')

    return " ".join(partes)


def generar_resumen(
    datos: DatosResumen,
) -> Tuple[str, str]:
    """
    Devuelve una tupla:

    (texto_resumen, fuente)

    donde la fuente puede ser:
    - "ia"
    - "plantilla"
    """

    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        return resumen_plantilla(datos), "plantilla"

    try:

        respuesta = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": "claude-3-5-haiku-20241022",
                "max_tokens": 200,
                "system": (
                    "Redacta un resumen corto en español para que "
                    "el jefe o el área de RRHH revise una solicitud "
                    "de vacaciones. Usa únicamente la información "
                    "recibida. No inventes datos ni realices cálculos "
                    "adicionales. Mantén un tono claro, objetivo y neutral."
                ),
                "messages": [
                    {
                        "rol": "user",
                        "content": (
                            f"nombre_empleado={datos.nombre_empleado}, "
                            f"fecha_inicio={datos.fecha_inicio}, "
                            f"fecha_fin={datos.fecha_fin}, "
                            f"dias_habiles={datos.dias_habiles}, "
                            f"saldo_antes_solicitud={datos.saldo_antes_solicitud}, "
                            f"tipo={datos.tipo}, "
                            f"motivo={datos.motivo}"
                        ),
                    }
                ],
            },
            timeout=10,
        )

        respuesta.raise_for_status()

        informacion = respuesta.json()

        texto = "\n".join(
            bloque.get("text", "")
            for bloque in informacion.get("content", [])
            if bloque.get("type") == "text"
        ).strip()

        if texto:
            return texto, "ia"

        return resumen_plantilla(datos), "plantilla"

    except Exception:
        return resumen_plantilla(datos), "plantilla"
