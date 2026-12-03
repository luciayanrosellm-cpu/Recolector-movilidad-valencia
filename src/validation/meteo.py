import pandas as pd


def validar_meteo(t: pd.DataFrame) -> dict:
    return {
        "Un registro por intervalo": not t["hora_dato"].duplicated().any(),
        "Temperatura entre -10 y 50 °C": bool(
            t["temperatura_c"].between(-10, 50).all()
        ),
        "Humedad entre 0 y 100 %": bool(t["humedad_pct"].between(0, 100).all()),
        "Precipitación y viento no negativos": bool(
            (t[["precipitacion_mm", "viento_kmh", "rachas_kmh"]] >= 0).all().all()
        ),
    }
