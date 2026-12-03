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
import logging
from datetime import datetime

from cleaning.meteo import limpiar_meteo
from cleaning.renfe import limpiar_avisos, limpiar_renfe
from cleaning.trafico import limpiar_trafico
from cleaning.valenbisi import limpiar_valenbisi
from utils import (RAIZ, RAW, SILVER, cargar_raw, descargar_raw, diagnostico,
                   miles)
from validation.meteo import validar_meteo
from validation.renfe import validar_avisos, validar_renfe
from validation.trafico import validar_trafico
from validation.valenbisi import validar_valenbisi

log = logging.getLogger("silver")


# ============================================================== orquestación
FUENTES = (
    {  # carpeta raw -> (archivo silver, limpieza, validación, clave del dato original)
        "valenbisi": (
            "valenbisi",
            limpiar_valenbisi,
            validar_valenbisi,
            ["number", "updated_at"],
        ),
        "meteo_actual": ("meteo", limpiar_meteo, validar_meteo, ["time"]),
        "renfe_retrasos": (
            "renfe_retrasos",
            limpiar_renfe,
            validar_renfe,
            ["captura", "trip_id"],
        ),
        "renfe_avisos": ("renfe_avisos", limpiar_avisos, validar_avisos, ["aviso_id"]),
        "trafico": ("trafico", limpiar_trafico, validar_trafico, ["captura", "gid"]),
    }
)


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
        resumen.append(
            (
                nombre,
                miles(antes["filas"]),
                antes["columnas"],
                miles(len(limpio)),
                limpio.shape[1],
                antes["duplicados_por_clave"],
            )
        )
        acciones = "\n".join(f"| {a} | {miles(n)} |" for a, n in reg.acciones)
        nulos = (
            ", ".join(f"{k} ({v})" for k, v in antes["nulos_por_columna"].items())
            or "ninguno"
        )
        verificacion = "\n".join(
            f"| {k} | {'Sí' if v else '**No**'} |" for k, v in controles.items()
        )
        secciones.append(
            f"### {nombre}\n\nNulos en el original: {nulos}.\n\n| Acción | Filas |\n|---|---|\n{acciones}\n\n"
            f"| Validación | Correcto |\n|---|---|\n{verificacion}"
        )
    tabla = "\n".join(
        f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in resumen
    )
    texto = (
        f"# Silver: antes y después de la limpieza\n\nGenerado por `src/silver.py` el {datetime.now():%d/%m/%Y %H:%M}.\n\n"
        f"| Fuente | Filas antes | Columnas antes | Filas después | Columnas después | Duplicados por clave (antes) |\n"
        f"|---|---|---|---|---|---|\n{tabla}\n\n## Detalle por fuente\n\n"
        + "\n\n".join(secciones)
        + "\n"
    )
    destino = RAIZ / "docs" / "evidencias" / "silver_antes_despues.md"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")
    log.info(
        "Validaciones: %s",
        "todas correctas" if todo_ok else "HAY FALLOS, revisa el informe",
    )
    return texto


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Genera la capa silver desde los datos del recolector"
    )
    parser.add_argument(
        "--descargar",
        action="store_true",
        help="Descarga antes los datos del recolector",
    )
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    if args.descargar or not RAW.exists():
        descargar_raw()
    print(construir_silver())


if __name__ == "__main__":
    main()
