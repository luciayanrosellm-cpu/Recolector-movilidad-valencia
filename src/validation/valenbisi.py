import pandas as pd

from utils import LAT_VALENCIA, LON_VALENCIA


def validar_valenbisi(t: pd.DataFrame) -> dict:
    return {
        "Clave estación + actualización única": not t.duplicated(
            ["estacion_id", "actualizado"]
        ).any(),
        "Sin nulos en estación, hora, bicis y anclajes": not t[
            [
                "estacion_id",
                "actualizado",
                "bicis",
                "anclajes_libres",
                "anclajes_totales",
            ]
        ]
        .isna()
        .any()
        .any(),
        "Bicis y anclajes no negativos": bool(
            (t[["bicis", "anclajes_libres"]] >= 0).all().all()
        ),
        "Bicis + libres <= total": bool(
            (t["bicis"] + t["anclajes_libres"] <= t["anclajes_totales"]).all()
        ),
        "Todas las estaciones en Valencia": bool(
            t["lon"].between(*LON_VALENCIA).all()
            and t["lat"].between(*LAT_VALENCIA).all()
        ),
    }
