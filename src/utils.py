import io
import json
import shutil
import zipfile
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
import requests

import logging

log = logging.getLogger("recolector")

CABECERAS = {"User-Agent": "recolector-movilidad-valencia (proyecto academico)"}


URL_RECOLECTOR = "https://codeload.github.com/luciayanrosellm-cpu/Recolector-movilidad-valencia/zip/refs/heads/main"


RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
SILVER = RAIZ / "data" / "silver"


# Límites aproximados de la ciudad de Valencia (para detectar estaciones fuera de servicio real).
LON_VALENCIA = (-0.60, -0.20)
LAT_VALENCIA = (39.35, 39.60)


def geojson_a_tabla(contenido: bytes, con_coordenadas: bool) -> pd.DataFrame:
    """
    Convierte el contenido de un GeoJSON en un DataFrame de Pandas.

    Extrae las propiedades de cada entidad del GeoJSON y, opcionalmente,
    incorpora las coordenadas geográficas de las geometrías de tipo Point.
    """
    filas = []
    for entidad in json.loads(contenido).get("features", []):
        fila = dict(entidad.get("properties") or {})
        geometria = entidad.get("geometry") or {}
        if con_coordenadas and geometria.get("type") == "Point":
            fila["lon"], fila["lat"] = geometria["coordinates"][:2]
        filas.append(fila)
    return pd.DataFrame(filas)


def descargar(url: str, cabeceras: dict | None = None, timeout: int = 60) -> bytes:
    """
    Descarga el contenido de un recurso mediante una petición HTTP GET.

    Combina las cabeceras predeterminadas con las proporcionadas
    y comprueba que la respuesta HTTP no contenga errores.
    """
    respuesta = requests.get(
        url, headers={**CABECERAS, **(cabeceras or {})}, timeout=timeout
    )
    respuesta.raise_for_status()
    return respuesta.content


def guardar(tabla: pd.DataFrame, raiz: Path, fuente: str, ahora: datetime) -> Path:
    """
    Guarda un DataFrame como archivo CSV comprimido con GZIP.

    Organiza los archivos en directorios por fuente y fecha,
    utilizando la hora como nombre del archivo.
    """
    destino = raiz / fuente / ahora.strftime("%Y/%m/%d") / f"{ahora:%H%M}.csv.gz"
    destino.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(destino, index=False, compression="gzip")
    log.info("%s: %d filas -> %s", fuente, len(tabla), destino)
    return destino


def ultimo_gtfs(raiz: Path, operador: str) -> Path | None:
    """
    Obtiene el último archivo GTFS ZIP disponible de un operador.

    Busca los archivos ZIP dentro del directorio correspondiente
    al operador y devuelve el último según su orden lexicográfico.
    """
    archivos = sorted((raiz / "gtfs" / operador).glob("*.zip"))
    return archivos[-1] if archivos else None


def a_hora_madrid(serie: pd.Series) -> pd.Series:
    """
    '2026-11-19T10:01:00+01:00' -> datetime sin zona, en hora de Madrid
    (el recolector ya guarda esa hora).
    """
    return pd.to_datetime(serie.str.slice(0, 19), format="ISO8601")


def diagnostico(tabla: pd.DataFrame, clave: list[str]) -> dict:
    """
    Resumen de calidad: dimensiones, nulos y duplicados por clave
    (sin contar la columna 'archivo').
    """
    tabla = tabla.drop(columns="archivo", errors="ignore")
    return {
        "filas": len(tabla),
        "columnas": tabla.shape[1],
        "nulos_por_columna": tabla.isna().sum()[lambda s: s > 0].to_dict(),
        "duplicados_por_clave": int(tabla.duplicated(clave).sum()),
    }


def descargar_raw() -> None:
    """
    Descarga los CSV del recolector (repositorio público) en data/raw, sin modificarlos.
    """
    log.info("Descargando datos del recolector…")
    with urlopen(URL_RECOLECTOR, timeout=300) as respuesta:
        contenido = respuesta.read()
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        prefijo = z.namelist()[0].split("/")[0] + "/data/raw/"
        if RAW.exists():
            shutil.rmtree(RAW)
        for nombre in z.namelist():
            if nombre.startswith(prefijo) and nombre.endswith(".csv.gz"):
                destino = RAW / nombre[len(prefijo) :]
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(z.read(nombre))


def cargar_raw(fuente: str) -> pd.DataFrame:
    """
    Une todas las capturas de una fuente. Añade el archivo de origen para trazabilidad.
    """
    archivos = sorted((RAW / fuente).rglob("*.csv.gz"))
    if not archivos:
        raise FileNotFoundError(
            f"No hay datos en {RAW / fuente}. Ejecuta con --descargar."
        )
    partes = []
    for archivo in archivos:
        tabla = pd.read_csv(
            archivo, dtype=str
        )  # todo como texto: los tipos se fijan en la limpieza
        tabla["archivo"] = archivo.relative_to(RAW).as_posix()
        partes.append(tabla)
    return pd.concat(partes, ignore_index=True)


@dataclass
class Registro:
    """
    Lleva la cuenta de lo que hace la limpieza, para el informe antes/después.
    """

    fuente: str
    filas_inicio: int = 0
    acciones: list[tuple[str, int]] = field(default_factory=list)

    def anotar(self, accion: str, filas: int) -> None:
        self.acciones.append((accion, int(filas)))
        log.info("%s · %s: %d filas", self.fuente, accion, filas)


def miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")
