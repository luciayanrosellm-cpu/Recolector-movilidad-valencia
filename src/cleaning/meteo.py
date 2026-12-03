import pandas as pd

from utils import Registro, a_hora_madrid


def limpiar_meteo(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("meteo", len(raw))
    t = pd.DataFrame(
        {
            "hora_dato": pd.to_datetime(
                raw["time"], format="ISO8601"
            ),  # inicio del intervalo de 15 min (Madrid)
            "captura": a_hora_madrid(raw["captura"]),
            "temperatura_c": pd.to_numeric(raw["temperature_2m"]),
            "humedad_pct": pd.to_numeric(raw["relative_humidity_2m"]),
            "precipitacion_mm": pd.to_numeric(raw["precipitation"]),
            "codigo_tiempo": pd.to_numeric(raw["weather_code"]).astype("Int64"),
            "viento_kmh": pd.to_numeric(raw["wind_speed_10m"]),
            "rachas_kmh": pd.to_numeric(raw["wind_gusts_10m"]),
        }
    )
    reg.anotar("Tipos corregidos", len(t))
    # Open-Meteo actualiza cada 15 min y el recolector pasa más a menudo: el mismo intervalo aparece varias veces.
    repetidas = t.duplicated("hora_dato", keep="last")
    reg.anotar(
        "Eliminadas: mismo intervalo de 15 min leído en varias capturas (se queda la última)",
        repetidas.sum(),
    )
    t = t[~repetidas]
    return t.sort_values("hora_dato").reset_index(drop=True), reg
