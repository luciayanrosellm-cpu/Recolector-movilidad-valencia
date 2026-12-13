# Datos

## Origen

Los datos los recoge cada 10 minutos el [recolector de movilidad](https://github.com/luciayanrosellm-cpu/Recolector-movilidad-valencia), un repositorio público del equipo. Guarda una foto de cada fuente en `data/raw/<fuente>/AAAA/MM/DD/HHMM.csv.gz`. Fuentes, licencias y frecuencias: [docs/entregas/01_python.md](../docs/entregas/01_python.md#2-fichas-de-las-fuentes).

## Qué se versiona en GitHub

| Ruta | En el repositorio | Cómo se obtiene |
|---|---|---|
| `data/raw/` | **Sí** (commits del recolector / Actions) | Ya viene al clonar; también `python src/silver.py --descargar` (trae el tip de `main`) |
| `data/silver/` | **No** (está en `.gitignore`) | Se regenera en local con `python src/silver.py` |
| `data/silver_csv/` | **No** (está en `.gitignore`) | Opcional: `python src/exportar_csv.py` |

`data/raw/` **sí está versionado** en GitHub: son las capturas históricas del recolector. `data/silver/` y `data/silver_csv/` se generan en local y no se suben.

## Cómo obtener la muestra y generar silver

Desde la raíz del repositorio:

```bash
pip install -r requirements.txt
python src/silver.py --descargar
```

1. Descarga los CSV del recolector en `data/raw/` (copia sin modificar del tip actual). Para reproducir **exactamente** la muestra de la entrega (cifras de `docs/entregas/01_python.md`), usad el commit de datos `e88d3e21fd7e17bf3eb5ade0d2236d9912fd18c8` en una carpeta aparte — ver [Muestra de entrega vs datos en curso](../docs/entregas/01_python.md#muestra-de-entrega-vs-datos-en-curso). No ejecutéis `--descargar` sobre esa carpeta si queréis conservar esa muestra.
2. Limpia y valida cada fuente.
3. Guarda `data/silver/<fuente>.parquet` y regenera el informe `docs/evidencias/silver_antes_despues.md` (las cifras crecerán si usáis el tip actual).

Sin `--descargar`, reutiliza lo que ya haya en `data/raw/`.

## Capa silver

| Archivo | Una fila es… | Clave | Campos principales |
|---|---|---|---|
| `valenbisi.parquet` | una estación en una actualización de la fuente | `estacion_id`, `actualizado` | bicis, anclajes libres, anclajes totales, anclajes no operativos, coordenadas |
| `meteo.parquet` | un intervalo de 15 min | `hora_dato` | temperatura, humedad, precipitación, viento, rachas |
| `renfe_retrasos.parquet` | un tren de Cercanías Valencia en una captura | `captura`, `trip_id` | línea, retraso (s), cancelado, retraso atípico |
| `renfe_avisos.parquet` | un aviso | `aviso_id` | texto, líneas, primera y última aparición |
| `trafico.parquet` | un tramo en una captura | `captura`, `gid` | tramo, estado |

Todas las horas están en hora de Madrid.
