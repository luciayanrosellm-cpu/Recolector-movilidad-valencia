import pandas as pd

from utils import Registro, a_hora_madrid


# ============================================================== Cercanías (retrasos)
def limpiar_renfe(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("renfe_retrasos", len(raw))
    t = pd.DataFrame(
        {
            "captura": a_hora_madrid(raw["captura"]),
            "trip_id": raw["trip_id"],
            "route_id": raw["route_id"],
            "linea": raw["route_id"].str.extract(r"(C\d+)$")[0],  # "40T0013C6" -> "C6"
            "retraso_s": pd.to_numeric(raw["retraso_s"]).astype("Int64"),
            "proxima_parada": raw["proxima_parada"],
            "cancelado": raw["cancelado"].eq("1"),
        }
    )
    reg.anotar("Tipos corregidos y línea extraída de route_id", len(t))
    sin_linea = t["linea"].isna()
    reg.anotar("Eliminadas: route_id sin línea reconocible", sin_linea.sum())
    t = t[~sin_linea]
    # Un tren puede ir unos minutos adelantado, pero no más de media hora: un adelanto mayor
    # (se detectaron casos de -37 y -105 min) es un error de la fuente, no un dato real.
    adelanto_imposible = t["retraso_s"] < -1800
    reg.anotar(
        "Eliminadas: adelanto de más de 30 min (imposible en la práctica, error de la fuente)",
        adelanto_imposible.sum(),
    )
    t = t[~adelanto_imposible]
    # Se conservan y se marcan, porque no son errores:
    reg.anotar(
        "Conservadas: retraso negativo de hasta 30 min (el tren va adelantado)",
        (t["retraso_s"] < 0).sum(),
    )
    reg.anotar(
        "Conservadas: trenes cancelados (sin próxima parada)", t["cancelado"].sum()
    )
    reg.anotar(
        "Conservadas y marcadas: retraso > 60 min (poco habitual; revisar con los avisos)",
        (t["retraso_s"] > 3600).sum(),
    )
    t = t.assign(retraso_atipico=t["retraso_s"] > 3600)
    repetidas = t.duplicated(["captura", "trip_id"])
    reg.anotar("Eliminadas: mismo tren repetido en la misma captura", repetidas.sum())
    t = t[~repetidas]
    return t.sort_values(["captura", "trip_id"]).reset_index(drop=True), reg


# ============================================================== Cercanías (avisos)
def limpiar_avisos(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("renfe_avisos", len(raw))
    t = raw.assign(
        captura=a_hora_madrid(raw["captura"]),
        descripcion=raw["descripcion"].str.replace(r"\s+", " ", regex=True).str.strip(),
    )
    # Cada aviso se repite en todas las capturas mientras está activo: se resume en una fila por aviso.
    t = t.groupby("aviso_id", as_index=False).agg(
        descripcion=("descripcion", "last"),
        causa=("causa", "last"),
        efecto=("efecto", "last"),
        lineas=("lineas", "last"),
        primera_vez=("captura", "min"),
        ultima_vez=("captura", "max"),
        capturas=("captura", "nunique"),
    )
    reg.anotar("Resumido: una fila por aviso con su primera y última aparición", len(t))
    reg.anotar(
        "Eliminada la columna 'titulo' (vacía en el 100 % de filas) y tabuladores del texto",
        len(t),
    )
    return t.sort_values("primera_vez").reset_index(drop=True), reg
