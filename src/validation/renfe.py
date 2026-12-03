import pandas as pd


def validar_renfe(t: pd.DataFrame) -> dict:
    return {
        "Clave captura + tren única": not t.duplicated(["captura", "trip_id"]).any(),
        "Todas las filas con línea": not t["linea"].isna().any(),
        "Retraso sin nulos": not t["retraso_s"].isna().any(),
        "Retraso entre -30 min y 6 h": bool(
            t["retraso_s"].between(-1800, 6 * 3600).all()
        ),
    }


def validar_avisos(t: pd.DataFrame) -> dict:
    return {
        "Un registro por aviso": not t["aviso_id"].duplicated().any(),
        "Primera aparición <= última": bool(
            (t["primera_vez"] <= t["ultima_vez"]).all()
        ),
    }
