from pathlib import Path

import pandas as pd

silver = Path("data/silver")
destino = Path("data/silver_csv")
destino.mkdir(exist_ok=True)
for archivo in silver.glob("*.parquet"):
    tabla = pd.read_parquet(archivo)
    tabla.to_csv(
        destino / f"{archivo.stem}.csv",
        index=False,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    )
    print(archivo.stem, len(tabla), "filas")
