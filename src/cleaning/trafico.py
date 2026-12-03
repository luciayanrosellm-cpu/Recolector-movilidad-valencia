import pandas as pd

from utils import Registro, a_hora_madrid


def limpiar_trafico(raw: pd.DataFrame) -> tuple[pd.DataFrame, Registro]:
    reg = Registro("trafico", len(raw))
    idtramo = pd.to_numeric(raw["idtramo"])
    desde_fiware = pd.to_numeric(raw["fiwareid"].str.extract(r"(\d+)$")[0])
    t = pd.DataFrame(
        {
            "captura": a_hora_madrid(raw["captura"]),
            "gid": pd.to_numeric(raw["gid"]).astype("Int64"),
            "tramo_id": idtramo.fillna(desde_fiware).astype("Int64"),
            "denominacion": raw["denominacion"],
            "estado": pd.to_numeric(raw["estado"]).astype(
                "Int64"
            ),  # nulo = la fuente no informa
        }
    )
    reg.anotar("Tipos corregidos; eliminada la columna 'the_geom' (vacía)", len(t))
    reg.anotar(
        "Recuperado tramo_id desde 'fiwareid' cuando falta 'idtramo'",
        (idtramo.isna() & desde_fiware.notna()).sum(),
    )
    reg.anotar(
        "Conservadas con estado nulo (sin dato de la fuente, no es tráfico fluido)",
        t["estado"].isna().sum(),
    )
    repetidas = t.duplicated(["captura", "gid"])
    reg.anotar("Eliminadas: mismo tramo repetido en la misma captura", repetidas.sum())
    t = t[~repetidas]
    return t.sort_values(["captura", "gid"]).reset_index(drop=True), reg
