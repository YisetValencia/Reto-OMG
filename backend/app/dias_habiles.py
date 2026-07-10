from datetime import date, timedelta
from typing import Set, List


def calcular_domingo_pascua(anio: int) -> date:
    """
    Calcula la fecha del Domingo de Pascua.
    """

    a = anio % 19
    b = anio // 100
    c = anio % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451

    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1

    return date(anio, mes, dia)


def siguiente_lunes(fecha: date) -> date:
    """
    Si la fecha no cae un lunes, la traslada al lunes siguiente
    (Ley Emiliani).
    """

    dia_semana = fecha.weekday()

    if dia_semana == 0:
        return fecha

    dias_faltantes = 7 - dia_semana

    return fecha + timedelta(days=dias_faltantes)


def festivos_colombia(anio: int) -> Set[date]:
    """
    Devuelve el conjunto de festivos colombianos de un año.
    """

    festivos: List[date] = []

    # Festivos fijos

    festivos.append(date(anio, 1, 1))  # Año Nuevo
    festivos.append(date(anio, 5, 1))  # Día del Trabajo
    festivos.append(date(anio, 7, 20))  # Independencia
    festivos.append(date(anio, 8, 7))  # Batalla de Boyacá
    festivos.append(date(anio, 12, 8))  # Inmaculada Concepción
    festivos.append(date(anio, 12, 25))  # Navidad

    # Basados en Pascua

    pascua = calcular_domingo_pascua(anio)

    festivos.append(pascua - timedelta(days=3))  # Jueves Santo
    festivos.append(pascua - timedelta(days=2))  # Viernes Santo

    ley_emiliani = [
        date(anio, 1, 6),  # Reyes Magos
        date(anio, 3, 19),  # San José
        pascua + timedelta(days=43),  # Ascensión del Señor
        pascua + timedelta(days=64),  # Corpus Christi
        pascua + timedelta(days=71),  # Sagrado Corazón
        date(anio, 6, 29),  # San Pedro y San Pablo
        date(anio, 8, 15),  # Asunción de la Virgen
        date(anio, 10, 12),  # Día de la Raza
        date(anio, 11, 1),  # Todos los Santos
        date(anio, 11, 11),  # Independencia de Cartagena
    ]

    for fecha in ley_emiliani:
        festivos.append(siguiente_lunes(fecha))

    return set(festivos)


def es_fin_de_semana(fecha: date) -> bool:
    """
    Retorna True si la fecha corresponde a sábado o domingo.
    """
    return fecha.weekday() >= 5


def contar_dias_habiles(
    fecha_inicio: date,
    fecha_fin: date,
) -> int:
    """
    Cuenta los días hábiles entre dos fechas
    (incluyendo ambas fechas).
    """

    if fecha_fin < fecha_inicio:
        raise ValueError("La fecha final no puede ser anterior a la fecha inicial.")

    anios = range(
        fecha_inicio.year,
        fecha_fin.year + 1,
    )

    conjunto_festivos: Set[date] = set()

    for anio in anios:
        conjunto_festivos |= festivos_colombia(anio)

    dias_habiles = 0

    fecha_actual = fecha_inicio

    while fecha_actual <= fecha_fin:

        if not es_fin_de_semana(fecha_actual) and fecha_actual not in conjunto_festivos:
            dias_habiles += 1

        fecha_actual += timedelta(days=1)

    return dias_habiles


def festivos_en_rango(
    fecha_inicio: date,
    fecha_fin: date,
) -> List[str]:
    """
    Devuelve los festivos comprendidos entre dos fechas.
    """

    anios = range(
        fecha_inicio.year,
        fecha_fin.year + 1,
    )

    conjunto_festivos: Set[date] = set()

    for anio in anios:
        conjunto_festivos |= festivos_colombia(anio)

    resultado = []

    fecha_actual = fecha_inicio

    while fecha_actual <= fecha_fin:

        if fecha_actual in conjunto_festivos:
            resultado.append(fecha_actual.isoformat())

        fecha_actual += timedelta(days=1)

    return resultado
