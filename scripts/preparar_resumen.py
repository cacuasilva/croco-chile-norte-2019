"""Construye un resumen mensual de temperatura y salinidad superficial de CROCO.

Entrada: doce archivos NetCDF3 de promedios para 2019. El origen temporal
corresponde a la configuración de esta simulación: 2000-01-01 00:00:00.
"""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from netcdf3_read import NetCDF3


MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)
ORIGEN_TIEMPO = datetime(2000, 1, 1)


def ruta_mes(directorio: Path, mes: str) -> Path:
    nombre = "croco_avg.nc" if mes == "diciembre" else f"croco_avg_{mes}2019.nc"
    return directorio / nombre


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directorio", type=Path, help="Carpeta con los 12 archivos croco_avg")
    parser.add_argument("salida", type=Path, help="Ruta del resumen .npz")
    args = parser.parse_args()

    rutas = [ruta_mes(args.directorio, mes) for mes in MESES]
    faltantes = [ruta.name for ruta in rutas if not ruta.is_file()]
    if faltantes:
        parser.error("Faltan archivos: " + ", ".join(faltantes))

    resultado = {nombre: [] for nombre in ("temp", "salt")}
    registros, inicios, finales = [], [], []

    with NetCDF3(rutas[0]) as primero:
        lon = primero.array("lon_rho").astype(np.float32)
        lat = primero.array("lat_rho").astype(np.float32)
        profundidad = primero.array("h").astype(np.float32)
        agua = primero.array("mask_rho") == 1

    for indice, (mes, ruta) in enumerate(zip(MESES, rutas), start=1):
        with NetCDF3(ruta) as archivo:
            tiempos = archivo.array("time")
            fechas = [ORIGEN_TIEMPO + timedelta(seconds=float(t)) for t in tiempos]
            if not fechas or any(fecha.year != 2019 or fecha.month != indice for fecha in fechas):
                raise ValueError(f"Fechas fuera de {mes} de 2019: {ruta.name}")
            if archivo.variables["temp"]["shape"][-2:] != lon.shape:
                raise ValueError(f"Grilla incompatible: {ruta.name}")

            registros.append(len(fechas))
            inicios.append(fechas[0].isoformat())
            finales.append(fechas[-1].isoformat())
            for variable in resultado:
                suma = np.zeros(lon.shape, dtype=np.float64)
                for t in range(len(fechas)):
                    suma += archivo.array(variable, t)[-1]
                promedio = (suma / len(fechas)).astype(np.float32)
                resultado[variable].append(promedio)
        print(f"{mes}: {registros[-1]} registros, {inicios[-1]} a {finales[-1]}")

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        args.salida,
        lon=lon, lat=lat, depth=profundidad, water=agua,
        months=np.asarray(MESES), records=np.asarray(registros, dtype=np.int16),
        starts=np.asarray(inicios), ends=np.asarray(finales),
        temp=np.stack(resultado["temp"]), salt=np.stack(resultado["salt"]),
    )
    print(f"Resumen: {args.salida} | {sum(registros)} registros")


if __name__ == "__main__":
    main()

