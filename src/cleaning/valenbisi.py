import pandas as pd

from utils import LAT_VALENCIA, LON_VALENCIA, Registro, a_hora_madrid


def limpiar_valenbisi(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("valenbisi", len(raw))
    t = pd.DataFrame(
        {
            "estacion_id": pd.to_numeric(raw["number"]).astype("Int64"),
            # Hora en la que la fuente actualizó la estación (formato dd/mm/aaaa HH:MM:SS).
            "actualizado": pd.to_datetime(
                raw["updated_at"], format="%d/%m/%Y %H:%M:%S", errors="coerce"
            ),
            "captura": a_hora_madrid(raw["captura"]),
            # "119_C/ JAIME ROIG" -> "C/ JAIME ROIG"
            "nombre": raw["name"]
            .str.replace(r"^\d+_", "", regex=True)
            .str.replace("_", " ")
            .str.strip(),
            "direccion": raw["address"].str.strip(),
            "abierta": raw["open"].eq("T"),
            "acepta_tarjeta": raw["ticket"].eq("T"),
            "bicis": pd.to_numeric(raw["available"]).astype("Int64"),
            "anclajes_libres": pd.to_numeric(raw["free"]).astype("Int64"),
            "anclajes_totales": pd.to_numeric(raw["total"]).astype("Int64"),
            "lon": pd.to_numeric(raw["lon"]),
            "lat": pd.to_numeric(raw["lat"]),
        }
    )
    reg.anotar(
        "Tipos corregidos (números, fechas, booleanos) y nombre sin prefijo numérico",
        len(t),
    )

    sin_hora = t["actualizado"].isna()
    t.loc[sin_hora, "actualizado"] = t.loc[sin_hora, "captura"]
    reg.anotar(
        "Hora de actualización ilegible: se usa la hora de captura", sin_hora.sum()
    )

    fuera = ~(t["lon"].between(*LON_VALENCIA) & t["lat"].between(*LAT_VALENCIA))
    reg.anotar(
        "Eliminadas: estación fuera de Valencia (299 'LABMAD', pruebas en un laboratorio de Madrid)",
        fuera.sum(),
    )
    t = t[~fuera]

    incoherente = t["bicis"] + t["anclajes_libres"] > t["anclajes_totales"]
    reg.anotar(
        "Eliminadas: bicis + anclajes libres mayor que el total (imposible)",
        incoherente.sum(),
    )
    t = t[~incoherente]

    # Si dos capturas recogen la misma actualización de una estación, es la misma observación.
    repetidas = t.duplicated(["estacion_id", "actualizado"], keep="last")
    reg.anotar(
        "Eliminadas: misma estación y misma actualización recogidas dos veces",
        repetidas.sum(),
    )
    t = t[~repetidas]

    # No es un error: anclajes averiados o bloqueados. Se calcula para que quede explícito.
    t = t.assign(
        anclajes_no_operativos=t["anclajes_totales"] - t["bicis"] - t["anclajes_libres"]
    )
    reg.anotar(
        "Calculada anclajes_no_operativos (filas con alguno > 0)",
        (t["anclajes_no_operativos"] > 0).sum(),
    )
    return t.sort_values(["estacion_id", "actualizado"]).reset_index(drop=True), reg
