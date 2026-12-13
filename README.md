# Movilidad Valencia · Proyecto transversal Evolve

Asistente de movilidad cotidiana en Valencia: anticipa si un trayecto habitual se verá afectado por la disponibilidad de **Valenbisi**, el **tiempo** o los **retrasos de Cercanías**.

Máster de Data Science e IA · Edición 2026–2027

## Equipo

| Integrante | Usuario de GitHub |
|---|---|
| Lucía Rosell | [@luciayanrosellm-cpu](https://github.com/luciayanrosellm-cpu) |
| Marina Cañizo | [@MariCanizo](https://github.com/MariCanizo) |
| Rocío Ortega | [@rocioortegaaz](https://github.com/rocioortegaaz) |
| William Wagner | [@wagner97487](https://github.com/wagner97487) |

## Estado del proyecto

**Actividad 1 terminada · Idea candidata validada con datos reales.** Tenemos acceso automatizado a cuatro fuentes abiertas, más de dos semanas de muestra y una capa *silver* limpia y validada, lista para cargar en SQL (actividad 2).

| Actividad | Estado | Entrega |
|---|---|---|
| 0 · Equipos, ideas y repositorio | Entregada | [docs/entregas/00_ideas.md](docs/entregas/00_ideas.md) |
| 1 · Python: fuentes, EDA y limpieza | Entregada | [docs/entregas/01_python.md](docs/entregas/01_python.md) |
| 2 · SQL: modelo de datos y capa gold | En curso | — |
| 3 – 8 | Pendientes | — |

## Índice

- **Entrega de la actividad 1:** [docs/entregas/01_python.md](docs/entregas/01_python.md) — idea, fichas de fuentes, EDA, decisiones de limpieza, antes/después y conclusiones.
- **Datos (fuentes, cómo obtenerlos, variables):** [data/README.md](data/README.md)
- **EDA:** [notebooks/01_eda.ipynb](notebooks/01_eda.ipynb)
- **Pipeline raw → silver:** [src/silver.py](src/silver.py)
- **Informe antes/después (lo genera el pipeline):** [docs/evidencias/silver_antes_despues.md](docs/evidencias/silver_antes_despues.md)
- **Recolector de datos:** [recolector.py](recolector.py), [src/sources/](src/sources/) y [.github/workflows/recoger.yml](.github/workflows/recoger.yml) — ver [Recolector](#recolector).

## Cómo funciona

```
 Fuentes abiertas            Recolector (GitHub Actions,         Pipeline de limpieza
 (tiempo real)               cada 10 min, este repositorio)
 ───────────────             ───────────────────────────         ─────────────────────────────────
 Valenbisi        ┐                                               src/silver.py --descargar
 Tráfico          ├──►  guarda una foto de cada fuente  ──────►   data/raw/     (copia sin tocar)
 Open-Meteo       │     data/raw/<fuente>/AAAA/MM/DD/HHMM.csv.gz       │  limpieza + validación
 Renfe GTFS-RT    ┘                                                    ▼
                                                                  data/silver/<fuente>.parquet
                                                                  docs/evidencias/silver_antes_despues.md
```

1. **Recolector.** Las fuentes en tiempo real no guardan su histórico, así que un *workflow* de GitHub Actions las consulta cada 10 minutos y guarda cada foto como un CSV comprimido en `data/raw/` de este mismo repositorio. Funciona solo, sin ordenadores encendidos.
2. **Pipeline (`src/silver.py`).** Descarga la última versión de esos CSV en tu `data/raw/` local y, para cada fuente, sigue el mismo orden: **carga → diagnóstico → limpieza → validación → guardado**. Cada paso de limpieza responde a un problema detectado en el EDA y queda contado en el informe.
3. **Salida (capa silver).** Un Parquet por fuente en `data/silver/` (conserva fechas, enteros y booleanos) y un informe Markdown con la comparación antes/después y el resultado de cada validación.

| Silver | Una fila es… | Filas |
|---|---|---|
| `valenbisi.parquet` | una estación en una actualización | 473.915 |
| `meteo.parquet` | un intervalo de 15 min | 1.035 |
| `renfe_retrasos.parquet` | un tren de Cercanías en una captura | 46.330 |
| `renfe_avisos.parquet` | un aviso | 379 |
| `trafico.parquet` | un tramo en una captura | 796.950 |

*Cifras de la muestra entregada: 16/11/2026 11:04 – 01/12/2026 15:41.*

## Instrucciones de ejecución

Requisitos: Python 3.10 o superior.

```bash
git clone <URL de este repositorio>
cd <carpeta del repositorio>
pip install -r requirements.txt

python src/silver.py --descargar   # descarga los datos del recolector y genera silver
python src/silver.py               # reutiliza lo que ya hay en data/raw/
```

Tarda uno o dos minutos. Al final debe aparecer `Validaciones: todas correctas` y la tabla antes/después.

- **Notebook:** abrid `notebooks/01_eda.ipynb` y ejecutad *Run All*. Importa las funciones de `src/silver.py` (el proceso no está duplicado) y descarga los datos si no existen.
- **Ver silver en Excel (opcional):** `python src/exportar_csv.py` crea `data/silver_csv/` con CSV separados por `;`.
- **Muestra de entrega vs datos en curso:** las cifras de la tabla silver de arriba (y de [docs/entregas/01_python.md](docs/entregas/01_python.md)) corresponden a la muestra del 16/11/2026 – 01/12/2026 (informe en commit `abfeb7865…`; datos en `e88d3e21f…`). `--descargar` trae el tip de `main` (más capturas) y **sustituye** el `data/raw/` local: para reproducir la muestra sin pisar los datos actuales, usad una carpeta o *worktree* aparte — ver [reproducibilidad](docs/entregas/01_python.md#muestra-de-entrega-vs-datos-en-curso).

`data/raw/` **sí está versionado** en GitHub (lo mantiene el recolector; no lo toquéis a mano). `data/silver/` y `data/silver_csv/` **no** se suben: se regeneran en local con los comandos anteriores.

## Recolector

| Carpeta en `data/raw/` | Qué contiene | Frecuencia | Fuente |
|---|---|---|---|
| `valenbisi/` | Bicis y anclajes libres por estación | Cada 10 min | Ajuntament de València · CC BY 4.0 |
| `trafico/` | Estado de cada tramo | Cada 10 min | Ajuntament de València · CC BY 4.0 |
| `meteo_actual/` | Temperatura, lluvia, viento y rachas | Cada 10 min | Open-Meteo · CC BY 4.0 (API gratis no comercial, con límites) |
| `meteo_prevision/` | Previsión horaria de 48 h | Cada hora | Open-Meteo · CC BY 4.0 (API gratis no comercial, con límites) |
| `renfe_retrasos/`, `renfe_avisos/` | Retrasos, cancelaciones y avisos de Cercanías Valencia | Captura cada 10 min (fuente ~20 s) | Renfe GTFS-RT · CC BY 4.0 |
| `gtfs/` | Horarios oficiales de EMT, Renfe y Metrovalencia | Una vez al día, si cambian | EMT, Renfe (CC BY 4.0), FGV vía NAP |

Cada ejecución crea archivos nuevos (`AAAA/MM/DD/HHMM.csv.gz`) sin reescribir los anteriores; la columna `captura` es la hora de la foto (Madrid).

- **Automático:** el workflow [recoger.yml](.github/workflows/recoger.yml) se ejecuta cada 10 min y hace commit de los datos nuevos. Requiere *Settings › Actions › General › Workflow permissions › Read and write*. Clave opcional para Metrovalencia: secreto `NAP_API_KEY` (nunca en el código).
- **A mano:** `python recolector.py` (todas las fuentes) o `python recolector.py --fuentes valenbisi meteo`.
- **Mantenimiento:** revisad la pestaña *Actions* una vez por semana; si una fuente cambia de formato, falla solo esa y el resto se sigue guardando.

El repositorio es **público** porque GitHub Actions es gratuito sin límite en repositorios públicos (en uno privado, ejecutar cada 10 minutos agota los minutos gratuitos). Los datos son abiertos y no hay credenciales en el código.

## Estructura
```
│
├── .github/
│   └── workflows/
│       └── recoger.yml
│
├── data/
│   ├── README.md
│   └── raw/                    # versionado en GitHub (recolector)
│       ├── valenbisi/
│       ├── trafico/
│       ├── meteo_actual/
│       ├── meteo_prevision/
│       ├── renfe_retrasos/
│       ├── renfe_avisos/
│       └── gtfs/
│
├── docs/
│   ├── entregas/
│   │   ├── 00_ideas.md
│   │   └── 01_python.md
│   └── evidencias/
│       └── silver_antes_despues.md
│
├── notebooks/
│   └── 01_eda.ipynb
│
├── src/
│   ├── sources/                # clientes del recolector
│   │   ├── valenbisi.py
│   │   ├── trafico.py
│   │   ├── meteo.py
│   │   ├── renfe.py
│   │   └── gtfs.py
│   ├── cleaning/
│   │   ├── valenbisi.py
│   │   ├── trafico.py
│   │   ├── meteo.py
│   │   └── renfe.py
│   ├── validation/
│   │   ├── valenbisi.py
│   │   ├── trafico.py
│   │   ├── meteo.py
│   │   └── renfe.py
│   ├── exportar_csv.py
│   ├── silver.py
│   └── utils.py
│
├── README.md
├── requirements.txt
└── recolector.py
```

`data/silver/` y `data/silver_csv/` se crean en local al ejecutar el pipeline; no aparecen en el árbol del repositorio.

## Pendientes

- Añadir el calendario de festivos de Valencia.
- Revisar con los avisos los retrasos de más de 1 h de la C6.

## Atribución de datos

Valenbisi y estado del tráfico: Ajuntament de València, [portal de datos abiertos](https://opendata.vlci.valencia.es), CC BY 4.0. Tiempo: [Open-Meteo.com](https://open-meteo.com), [CC BY 4.0](https://open-meteo.com/en/license) (API gratuita no comercial, [términos](https://open-meteo.com/en/terms)). Cercanías: Renfe — [retrasos](https://data.renfe.com/es/dataset/horarios-viaje-cercanias), [avisos](https://data.renfe.com/dataset/incidencias-avisos) y [horarios GTFS](https://data.renfe.com/es/dataset/horarios-cercanias), CC BY 4.0 (transformación y redistribución con atribución).
