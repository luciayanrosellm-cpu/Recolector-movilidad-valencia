import pandas as pd


def validar_trafico(t: pd.DataFrame) -> dict:
    return {
        "Clave captura + gid única": not t.duplicated(["captura", "gid"]).any(),
        "Estado dentro de los códigos de la fuente (0-9) o nulo": bool(
            t["estado"].dropna().between(0, 9).all()
        ),
    }
