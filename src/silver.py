"""
Pipeline de limpieza: datos originales del recolector (raw) -> datos limpios por fuente (silver).

Orden de cada fuente: carga -> diagnóstico -> limpieza -> validación -> guardado.
Cada paso de limpieza responde a un problema detectado en el EDA (notebooks/01_eda.ipynb)
y queda registrado con el número de filas afectadas.

Uso (desde la raíz del repositorio):
    pip install -r requirements.txt
    python src/silver.py --descargar      # descarga los datos del recolector y genera silver
    python src/silver.py                  # usa los datos que ya hay en data/raw

Entradas: data/raw/<fuente>/AAAA/MM/DD/HHMM.csv.gz  (copia sin modificar de lo que guarda el recolector)
Salidas:  data/silver/<fuente>.parquet  y  docs/evidencias/silver_antes_despues.md
"""
from __future__ import annotations

import argparse
import io
import logging
import shutil
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
SILVER = RAIZ / "data" / "silver"
URL_RECOLECTOR = "https://codeload.github.com/luciayanrosellm-cpu/Recolector-movilidad-valencia/zip/refs/heads/main"

# Límites aproximados de la ciudad de Valencia (para detectar estaciones fuera de servicio real).
LON_VALENCIA = (-0.60, -0.20)
LAT_VALENCIA = (39.35, 39.60)

log = logging.getLogger("silver")


# ============================================================== utilidades
@dataclass
class Registro:
    """Lleva la cuenta de lo que hace la limpieza, para el informe antes/después."""
    fuente: str
    filas_inicio: int = 0
    acciones: list[tuple[str, int]] = field(default_factory=list)

    def anotar(self, accion: str, filas: int) -> None:
        self.acciones.append((accion, int(filas)))
        log.info("%s · %s: %d filas", self.fuente, accion, filas)


def descargar_raw() -> None:
    """Descarga los CSV del recolector (repositorio público) en data/raw, sin modificarlos."""
    log.info("Descargando datos del recolector…")
    with urlopen(URL_RECOLECTOR, timeout=300) as respuesta:
        contenido = respuesta.read()
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        prefijo = z.namelist()[0].split("/")[0] + "/data/raw/"
        if RAW.exists():
            shutil.rmtree(RAW)
        for nombre in z.namelist():
            if nombre.startswith(prefijo) and nombre.endswith(".csv.gz"):
                destino = RAW / nombre[len(prefijo):]
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(z.read(nombre))


def cargar_raw(fuente: str) -> pd.DataFrame:
    """Une todas las capturas de una fuente. Añade el archivo de origen para trazabilidad."""
    archivos = sorted((RAW / fuente).rglob("*.csv.gz"))
    if not archivos:
        raise FileNotFoundError(f"No hay datos en {RAW / fuente}. Ejecuta con --descargar.")
    partes = []
    for archivo in archivos:
        tabla = pd.read_csv(archivo, dtype=str)  # todo como texto: los tipos se fijan en la limpieza
        tabla["archivo"] = archivo.relative_to(RAW).as_posix()
        partes.append(tabla)
    return pd.concat(partes, ignore_index=True)


def a_hora_madrid(serie: pd.Series) -> pd.Series:
    """'2026-11-19T10:01:00+01:00' -> datetime sin zona, en hora de Madrid (el recolector ya guarda esa hora)."""
    return pd.to_datetime(serie.str.slice(0, 19), format="ISO8601")


def miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def diagnostico(tabla: pd.DataFrame, clave: list[str]) -> dict:
    """Resumen de calidad: dimensiones, nulos y duplicados por clave (sin contar la columna 'archivo')."""
    tabla = tabla.drop(columns="archivo", errors="ignore")
    return {
        "filas": len(tabla),
        "columnas": tabla.shape[1],
        "nulos_por_columna": tabla.isna().sum()[lambda s: s > 0].to_dict(),
        "duplicados_por_clave": int(tabla.duplicated(clave).sum()),
    }


# ============================================================== Valenbisi
def limpiar_valenbisi(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("valenbisi", len(raw))
    t = pd.DataFrame({
        "estacion_id": pd.to_numeric(raw["number"]).astype("Int64"),
        # Hora en la que la fuente actualizó la estación (formato dd/mm/aaaa HH:MM:SS).
        "actualizado": pd.to_datetime(raw["updated_at"], format="%d/%m/%Y %H:%M:%S", errors="coerce"),
        "captura": a_hora_madrid(raw["captura"]),
        # "119_C/ JAIME ROIG" -> "C/ JAIME ROIG"
        "nombre": raw["name"].str.replace(r"^\d+_", "", regex=True).str.replace("_", " ").str.strip(),
        "direccion": raw["address"].str.strip(),
        "abierta": raw["open"].eq("T"),
        "acepta_tarjeta": raw["ticket"].eq("T"),
        "bicis": pd.to_numeric(raw["available"]).astype("Int64"),
        "anclajes_libres": pd.to_numeric(raw["free"]).astype("Int64"),
        "anclajes_totales": pd.to_numeric(raw["total"]).astype("Int64"),
        "lon": pd.to_numeric(raw["lon"]),
        "lat": pd.to_numeric(raw["lat"]),
    })
    reg.anotar("Tipos corregidos (números, fechas, booleanos) y nombre sin prefijo numérico", len(t))

    sin_hora = t["actualizado"].isna()
    t.loc[sin_hora, "actualizado"] = t.loc[sin_hora, "captura"]
    reg.anotar("Hora de actualización ilegible: se usa la hora de captura", sin_hora.sum())

    fuera = ~(t["lon"].between(*LON_VALENCIA) & t["lat"].between(*LAT_VALENCIA))
    reg.anotar("Eliminadas: estación fuera de Valencia (299 'LABMAD', pruebas en un laboratorio de Madrid)", fuera.sum())
    t = t[~fuera]

    incoherente = t["bicis"] + t["anclajes_libres"] > t["anclajes_totales"]
    reg.anotar("Eliminadas: bicis + anclajes libres mayor que el total (imposible)", incoherente.sum())
    t = t[~incoherente]

    # Si dos capturas recogen la misma actualización de una estación, es la misma observación.
    repetidas = t.duplicated(["estacion_id", "actualizado"], keep="last")
    reg.anotar("Eliminadas: misma estación y misma actualización recogidas dos veces", repetidas.sum())
    t = t[~repetidas]

    # No es un error: anclajes averiados o bloqueados. Se calcula para que quede explícito.
    t = t.assign(anclajes_no_operativos=t["anclajes_totales"] - t["bicis"] - t["anclajes_libres"])
    reg.anotar("Calculada anclajes_no_operativos (filas con alguno > 0)", (t["anclajes_no_operativos"] > 0).sum())
    return t.sort_values(["estacion_id", "actualizado"]).reset_index(drop=True), reg


def validar_valenbisi(t: pd.DataFrame) -> dict:
    return {
        "Clave estación + actualización única": not t.duplicated(["estacion_id", "actualizado"]).any(),
        "Sin nulos en estación, hora, bicis y anclajes": not t[["estacion_id", "actualizado", "bicis", "anclajes_libres", "anclajes_totales"]].isna().any().any(),
        "Bicis y anclajes no negativos": bool((t[["bicis", "anclajes_libres"]] >= 0).all().all()),
        "Bicis + libres <= total": bool((t["bicis"] + t["anclajes_libres"] <= t["anclajes_totales"]).all()),
        "Todas las estaciones en Valencia": bool(t["lon"].between(*LON_VALENCIA).all() and t["lat"].between(*LAT_VALENCIA).all()),
    }


# ============================================================== Meteorología
def limpiar_meteo(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("meteo", len(raw))
    t = pd.DataFrame({
        "hora_dato": pd.to_datetime(raw["time"], format="ISO8601"),   # inicio del intervalo de 15 min (Madrid)
        "captura": a_hora_madrid(raw["captura"]),
        "temperatura_c": pd.to_numeric(raw["temperature_2m"]),
        "humedad_pct": pd.to_numeric(raw["relative_humidity_2m"]),
        "precipitacion_mm": pd.to_numeric(raw["precipitation"]),
        "codigo_tiempo": pd.to_numeric(raw["weather_code"]).astype("Int64"),
        "viento_kmh": pd.to_numeric(raw["wind_speed_10m"]),
        "rachas_kmh": pd.to_numeric(raw["wind_gusts_10m"]),
    })
    reg.anotar("Tipos corregidos", len(t))
    # Open-Meteo actualiza cada 15 min y el recolector pasa más a menudo: el mismo intervalo aparece varias veces.
    repetidas = t.duplicated("hora_dato", keep="last")
    reg.anotar("Eliminadas: mismo intervalo de 15 min leído en varias capturas (se queda la última)", repetidas.sum())
    t = t[~repetidas]
    return t.sort_values("hora_dato").reset_index(drop=True), reg


def validar_meteo(t: pd.DataFrame) -> dict:
    return {
        "Un registro por intervalo": not t["hora_dato"].duplicated().any(),
        "Temperatura entre -10 y 50 °C": bool(t["temperatura_c"].between(-10, 50).all()),
        "Humedad entre 0 y 100 %": bool(t["humedad_pct"].between(0, 100).all()),
        "Precipitación y viento no negativos": bool((t[["precipitacion_mm", "viento_kmh", "rachas_kmh"]] >= 0).all().all()),
    }


# ============================================================== Cercanías (retrasos)
def limpiar_renfe(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("renfe_retrasos", len(raw))
    t = pd.DataFrame({
        "captura": a_hora_madrid(raw["captura"]),
        "trip_id": raw["trip_id"],
        "route_id": raw["route_id"],
        "linea": raw["route_id"].str.extract(r"(C\d+)$")[0],          # "40T0013C6" -> "C6"
        "retraso_s": pd.to_numeric(raw["retraso_s"]).astype("Int64"),
        "proxima_parada": raw["proxima_parada"],
        "cancelado": raw["cancelado"].eq("1"),
    })
    reg.anotar("Tipos corregidos y línea extraída de route_id", len(t))
    sin_linea = t["linea"].isna()
    reg.anotar("Eliminadas: route_id sin línea reconocible", sin_linea.sum())
    t = t[~sin_linea]
    # Un tren puede ir unos minutos adelantado, pero no más de media hora: un adelanto mayor
    # (se detectaron casos de -37 y -105 min) es un error de la fuente, no un dato real.
    adelanto_imposible = t["retraso_s"] < -1800
    reg.anotar("Eliminadas: adelanto de más de 30 min (imposible en la práctica, error de la fuente)", adelanto_imposible.sum())
    t = t[~adelanto_imposible]
    # Se conservan y se marcan, porque no son errores:
    reg.anotar("Conservadas: retraso negativo de hasta 30 min (el tren va adelantado)", (t["retraso_s"] < 0).sum())
    reg.anotar("Conservadas: trenes cancelados (sin próxima parada)", t["cancelado"].sum())
    reg.anotar("Conservadas y marcadas: retraso > 60 min (poco habitual; revisar con los avisos)", (t["retraso_s"] > 3600).sum())
    t = t.assign(retraso_atipico=t["retraso_s"] > 3600)
    repetidas = t.duplicated(["captura", "trip_id"])
    reg.anotar("Eliminadas: mismo tren repetido en la misma captura", repetidas.sum())
    t = t[~repetidas]
    return t.sort_values(["captura", "trip_id"]).reset_index(drop=True), reg


def validar_renfe(t: pd.DataFrame) -> dict:
    return {
        "Clave captura + tren única": not t.duplicated(["captura", "trip_id"]).any(),
        "Todas las filas con línea": not t["linea"].isna().any(),
        "Retraso sin nulos": not t["retraso_s"].isna().any(),
        "Retraso entre -30 min y 6 h": bool(t["retraso_s"].between(-1800, 6 * 3600).all()),
    }


# ============================================================== Cercanías (avisos)
def limpiar_avisos(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("renfe_avisos", len(raw))
    t = raw.assign(captura=a_hora_madrid(raw["captura"]),
                   descripcion=raw["descripcion"].str.replace(r"\s+", " ", regex=True).str.strip())
    # Cada aviso se repite en todas las capturas mientras está activo: se resume en una fila por aviso.
    t = (t.groupby("aviso_id", as_index=False)
           .agg(descripcion=("descripcion", "last"), causa=("causa", "last"), efecto=("efecto", "last"),
                lineas=("lineas", "last"), primera_vez=("captura", "min"), ultima_vez=("captura", "max"),
                capturas=("captura", "nunique")))
    reg.anotar("Resumido: una fila por aviso con su primera y última aparición", len(t))
    reg.anotar("Eliminada la columna 'titulo' (vacía en el 100 % de filas) y tabuladores del texto", len(t))
    return t.sort_values("primera_vez").reset_index(drop=True), reg


def validar_avisos(t: pd.DataFrame) -> dict:
    return {"Un registro por aviso": not t["aviso_id"].duplicated().any(),
            "Primera aparición <= última": bool((t["primera_vez"] <= t["ultima_vez"]).all())}


# ============================================================== Tráfico
def limpiar_trafico(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("trafico", len(raw))
    idtramo = pd.to_numeric(raw["idtramo"])
    desde_fiware = pd.to_numeric(raw["fiwareid"].str.extract(r"(\d+)$")[0])
    t = pd.DataFrame({
        "captura": a_hora_madrid(raw["captura"]),
        "gid": pd.to_numeric(raw["gid"]).astype("Int64"),
        "tramo_id": idtramo.fillna(desde_fiware).astype("Int64"),
        "denominacion": raw["denominacion"],
        "estado": pd.to_numeric(raw["estado"]).astype("Int64"),       # nulo = la fuente no informa
    })
    reg.anotar("Tipos corregidos; eliminada la columna 'the_geom' (vacía)", len(t))
    reg.anotar("Recuperado tramo_id desde 'fiwareid' cuando falta 'idtramo'", (idtramo.isna() & desde_fiware.notna()).sum())
    reg.anotar("Conservadas con estado nulo (sin dato de la fuente, no es tráfico fluido)", t["estado"].isna().sum())
    repetidas = t.duplicated(["captura", "gid"])
    reg.anotar("Eliminadas: mismo tramo repetido en la misma captura", repetidas.sum())
    t = t[~repetidas]
    return t.sort_values(["captura", "gid"]).reset_index(drop=True), reg


def validar_trafico(t: pd.DataFrame) -> dict:
    return {"Clave captura + gid única": not t.duplicated(["captura", "gid"]).any(),
            "Estado dentro de los códigos de la fuente (0-9) o nulo": bool(t["estado"].dropna().between(0, 9).all())}


# ============================================================== orquestación
FUENTES = {  # carpeta raw -> (archivo silver, limpieza, validación, clave del dato original)
    "valenbisi": ("valenbisi", limpiar_valenbisi, validar_valenbisi, ["number", "updated_at"]),
    "meteo_actual": ("meteo", limpiar_meteo, validar_meteo, ["time"]),
    "renfe_retrasos": ("renfe_retrasos", limpiar_renfe, validar_renfe, ["captura", "trip_id"]),
    "renfe_avisos": ("renfe_avisos", limpiar_avisos, validar_avisos, ["aviso_id"]),
    "trafico": ("trafico", limpiar_trafico, validar_trafico, ["captura", "gid"]),
}


def construir_silver() -> str:
    SILVER.mkdir(parents=True, exist_ok=True)
    secciones, resumen, todo_ok = [], [], True
    for carpeta, (nombre, limpiar, validar, clave) in FUENTES.items():
        raw = cargar_raw(carpeta)
        antes = diagnostico(raw, clave)
        limpio, reg = limpiar(raw)
        controles = validar(limpio)
        todo_ok &= all(controles.values())
        limpio.to_parquet(SILVER / f"{nombre}.parquet", index=False)
        resumen.append((nombre, miles(antes["filas"]), antes["columnas"], miles(len(limpio)),
                        limpio.shape[1], antes["duplicados_por_clave"]))
        acciones = "\n".join(f"| {a} | {miles(n)} |" for a, n in reg.acciones)
        nulos = ", ".join(f"{k} ({v})" for k, v in antes["nulos_por_columna"].items()) or "ninguno"
        verificacion = "\n".join(f"| {k} | {'Sí' if v else '**No**'} |" for k, v in controles.items())
        secciones.append(f"### {nombre}\n\nNulos en el original: {nulos}.\n\n| Acción | Filas |\n|---|---|\n{acciones}\n\n"
                         f"| Validación | Correcto |\n|---|---|\n{verificacion}")
    tabla = "\n".join(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in resumen)
    texto = (f"# Silver: antes y después de la limpieza\n\nGenerado por `src/silver.py` el {datetime.now():%d/%m/%Y %H:%M}.\n\n"
             f"| Fuente | Filas antes | Columnas antes | Filas después | Columnas después | Duplicados por clave (antes) |\n"
             f"|---|---|---|---|---|---|\n{tabla}\n\n## Detalle por fuente\n\n" + "\n\n".join(secciones) + "\n")
    destino = RAIZ / "docs" / "evidencias" / "silver_antes_despues.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    log.info("Validaciones: %s", "todas correctas" if todo_ok else "HAY FALLOS, revisa el informe")
    return texto


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera la capa silver desde los datos del recolector")
    parser.add_argument("--descargar", action="store_true", help="Descarga antes los datos del recolector")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.descargar or not RAW.exists():
        descargar_raw()
    print(construir_silver())


if __name__ == "__main__":
    main()
