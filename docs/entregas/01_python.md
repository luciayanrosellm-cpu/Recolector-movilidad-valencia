# Actividad 1 · Python: fuentes de datos, EDA y limpieza

## 1. Idea candidata y datos necesarios

**Idea candidata:** asistente de movilidad cotidiana en Valencia, que anticipa si un trayecto habitual se verá afectado por la disponibilidad de Valenbisi, el tiempo o los retrasos de Cercanías.

**Por qué esta idea (actividad 0 → 1).** Entre las propuestas del equipo, esta ataca un problema real y diario: residentes (y también turistas) tienen que cruzar a mano varias apps para saber si su desplazamiento casa–trabajo–actividad se complica por falta de bicis/anclajes, lluvia/viento o retrasos de Cercanías. Las fuentes abiertas necesarias son accesibles sin registro (Valenbisi, Open-Meteo, Renfe GTFS-RT; el tráfico como complemento) y se refuerzan entre sí. El feedback del profesor orientó el alcance: **empezar por un trayecto habitual y pocas estaciones de Valenbisi**, mantener las **referencias temporales** (hora de salida, capturas) y, más adelante, valorar modelos predictivos **frente a baselines simples** (por ejemplo, la media a esa hora en días parecidos) antes de complicar el producto. El MVP se centra en ese trayecto acotado; el tráfico queda fuera del MVP y el calendario de festivos sigue pendiente.

| Necesidad del producto | Información | Variables principales | Estado |
|---|---|---|---|
| ¿Habrá bicis o anclajes en mi estación a la hora de salida? | Disponibilidad de Valenbisi en el tiempo | estación, hora, bicis, anclajes libres, capacidad, coordenadas | **Obtenido** (desde el 16/11/2026) |
| ¿Afectará el tiempo a mi trayecto? | Tiempo observado y previsto | temperatura, precipitación, viento, rachas | **Obtenido**, pero sin episodios de lluvia todavía |
| ¿Es el tren una buena alternativa? | Retrasos y avisos de Cercanías Valencia | línea, tren, retraso, cancelación, texto del aviso | **Obtenido** |
| Contexto del tráfico (ampliación) | Estado de los tramos | tramo, estado | **Obtenido**, fuera del MVP |
| Festivos | Calendario laboral de Valencia | fecha, tipo de día | **Pendiente** |

Las fuentes en tiempo real no guardan su pasado. Por eso el equipo creó un **recolector** que guarda una foto de cada fuente cada 10 minutos en un repositorio público: <https://github.com/luciayanrosellm-cpu/Recolector-movilidad-valencia>. Es la adquisición automatizada (ampliación opcional de esta actividad).

## 2. Fichas de las fuentes

### Valenbisi · disponibilidad

| Apartado | Detalle |
|---|---|
| Origen y acceso | Ajuntament de València, portal de datos abiertos: <https://opendata.vlci.valencia.es/dataset/valenbisi-disponibilitat-valenbisi-dsiponibilidad>. Servicio GeoJSON sin registro. Fecha de acceso: desde el 16/11/2026, automático |
| Condiciones de uso | **CC BY 4.0** (confirmado en la ficha del dataset): permite usar, transformar, redistribuir y publicar muestras citando la fuente |
| Protección y privacidad | Sin datos personales. Se puede compartir |
| Frecuencia y cobertura | La fuente se actualiza cada 10 min. Cubre las 275 estaciones del servicio en la ciudad. Retraso entre el hecho y el dato: inferior a 10 min |
| Granularidad | Una fila = una estación en una captura. Identificador: `number`. Campos: bicis (`available`), anclajes libres (`free`), capacidad (`total`), hora de actualización (`updated_at`), coordenadas |

### Estado del tráfico

| Apartado | Detalle |
|---|---|
| Origen y acceso | Ajuntament de València: <https://opendata.vlci.valencia.es/dataset/estat-transit-temps-real-estado-trafico-tiempo-real>. GeoJSON sin registro |
| Condiciones de uso | CC BY 4.0, según la ficha del portal |
| Protección y privacidad | Sin datos personales |
| Frecuencia y cobertura | La fuente se actualiza cada 3 min; el recolector guarda una foto cada 10 min. 462 tramos de la ciudad |
| Granularidad | Una fila = un tramo en una captura. Identificador estable: `gid`. Estado: 0 fluido, 1 denso, 2 congestionado, 3 cortado |

### Meteorología · Open-Meteo

| Apartado | Detalle |
|---|---|
| Origen y acceso | <https://open-meteo.com>, API sin registro, coordenadas del centro de Valencia (39,47; −0,38) |
| Condiciones de uso | **CC BY 4.0** (confirmado el 13/12/2026 en <https://open-meteo.com/en/license> y <https://open-meteo.com/en/terms>). La API gratuita es para uso **no comercial**, con límites (p. ej. 10 000 llamadas/día, 5 000/hora, 600/minuto). Se puede copiar, transformar y redistribuir el material citando la fuente y enlazando la licencia (p. ej. «Weather data by Open-Meteo.com»). Alternativa oficial: AEMET OpenData (requiere clave gratuita) |
| Protección y privacidad | Sin datos personales |
| Frecuencia y cobertura | Observación en intervalos de 15 min (y previsión horaria de 48 h, guardada aparte). Un único punto para toda la ciudad: no recoge diferencias entre barrios |
| Granularidad | Una fila = un intervalo de 15 min. Campos: temperatura (°C), humedad (%), precipitación (mm), código de tiempo, viento y rachas (km/h) |

### Cercanías Valencia · retrasos y avisos (Renfe)

| Apartado | Detalle |
|---|---|
| Origen y acceso | Renfe, GTFS-Realtime: `gtfsrt.renfe.com/trip_updates.pb` y `alerts.pb`, sin registro. Se filtran a la zona de Valencia con los horarios oficiales (GTFS). Portales: [retrasos / trip updates](https://data.renfe.com/es/dataset/horarios-viaje-cercanias), [incidencias y avisos](https://data.renfe.com/dataset/incidencias-avisos), [horarios GTFS](https://data.renfe.com/es/dataset/horarios-cercanias) |
| Condiciones de uso | **CC BY 4.0** en los tres conjuntos (confirmado el 13/12/2026 en las fichas de Renfe Data). Permite usar, transformar y redistribuir citando a Renfe y la licencia. Uso académico/no comercial del proyecto compatible con esas condiciones |
| Protección y privacidad | Sin datos personales |
| Frecuencia y cobertura | La fuente publica retrasos y avisos con actualización ~**cada 20 s**; nuestro recolector guarda una foto cada **~10 min** (no sustituye el feed en tiempo real). Líneas C1 a C6 del núcleo de Valencia |
| Granularidad | Retrasos: una fila = un tren en una captura (clave `captura` + `trip_id`). Avisos: una fila = un aviso activo en una captura |

### Fuentes descartadas

Metrovalencia y la EMT no publican su tiempo real como datos abiertos. Solo se guardan sus horarios (GTFS) y **no se usan APIs no oficiales de sus apps**.

## 3. EDA y diagnóstico

El análisis completo, con código, tablas y gráficos, está en [`notebooks/01_eda.ipynb`](../../notebooks/01_eda.ipynb). Muestra analizada: del 16/11/2026 11:04 al 01/12/2026 15:41 (más de dos semanas).

| Fuente | Problema detectado | ¿Error o dato válido? | Decisión |
|---|---|---|---|
| Valenbisi | La estación 299 "LABMAD" está en un laboratorio de Madrid (1.337 filas) | Error para nuestro uso (estación de pruebas) | Se elimina |
| Valenbisi | 2 observaciones con bicis + libres > total (estaciones 65 y 42) | Error de la fuente (imposible) | Se eliminan |
| Valenbisi | En un 24,6 % de las observaciones, bicis + libres < total | Válido: anclajes averiados o bloqueados | Se conserva y se calcula `anclajes_no_operativos` |
| Valenbisi | `gid` cambia para una misma estación (hasta 17 valores) | — | Se usa `number` como identificador |
| Valenbisi | 56 repeticiones de estación y hora de actualización | Todas de la estación 299; 0 entre estaciones reales | Se eliminan con la estación 299; se mantiene la regla de deduplicación |
| Todas | Huecos de captura: 12 de más de 1 h, el mayor de 14 h, sobre todo del 16 al 19/11 | Limitación de cobertura | No se imputa. Una franja sin captura es falta de dato |
| Meteorología | El mismo intervalo de 15 min se lee varias veces (380 repeticiones) | Duplicado | Se queda una lectura por intervalo |
| Meteorología | Precipitación 0 en todo el periodo | Válido, pero limita el análisis | Se documenta como limitación |
| Cercanías | 2 adelantos de 37 y 105 min | Error de la fuente (imposible en la práctica) | Se eliminan |
| Cercanías | 1.793 adelantos de hasta 30 min | Válido: tren adelantado | Se conservan |
| Cercanías | 226 nulos en `proxima_parada` | Válido: trenes cancelados | Se conservan |
| Cercanías | 37 retrasos de más de 1 h (20 en la C6, 11 en la C3, 4 en la C2 y 2 en la C1) | Poco habitual; en la C3 coincide con avisos de servicio por autobús por obras | Se conservan y se marcan como atípicos. *(Pendiente: revisar con los avisos los de la C6.)* |
| Avisos | Cada aviso se repite en todas las capturas (29.779 filas, 379 avisos); `titulo` siempre vacío | Repetición esperada | Una fila por aviso con primera y última aparición; se elimina `titulo` |
| Tráfico | 10 % sin `idtramo` ni `denominacion`; 11 % sin estado; `the_geom` vacía | Falta de dato | Se recupera `tramo_id` de `fiwareid`; el estado nulo se deja nulo; se elimina `the_geom`. No se elimina ninguna fila: no hay duplicados ni estados fuera de rango |

## 4. Pipeline de limpieza

Código: [`src/silver.py`](../../src/silver.py). Orden: carga → diagnóstico → limpieza → validación → guardado. Cada transformación responde a un problema de la tabla anterior y queda contada en el informe. El notebook importa estas funciones; el proceso no está duplicado.

- **Carga:** une los CSV de `data/raw/`, copia sin modificar de lo que guarda el recolector. Se puede volver a obtener con `python src/silver.py --descargar`.
- **Validación:** claves únicas, ausencia de nulos en campos necesarios, rangos y reglas del dominio (por ejemplo, bicis + libres ≤ total, estaciones dentro de Valencia). Todas correctas.
- **Salida:** `data/silver/<fuente>.parquet`. Parquet conserva los tipos (fechas, enteros, booleanos), que en CSV se perderían.

## 5. Antes y después

Informe completo de la **muestra de entrega** (congelada): [`docs/evidencias/silver_antes_despues.md`](../evidencias/silver_antes_despues.md). Cifras alineadas con el notebook [`notebooks/01_eda.ipynb`](../../notebooks/01_eda.ipynb).

| Fuente | Filas antes | Columnas antes | Filas después | Columnas después | Duplicados por clave (antes) |
|---|---|---|---|---|---|
| valenbisi | 475.254 | 14 | 473.915 | 13 | 56 |
| meteo | 1.415 | 10 | 1.035 | 8 | 380 |
| renfe_retrasos | 46.332 | 6 | 46.330 | 8 | 0 |
| renfe_avisos | 29.779 | 8 | 379 | 8 | 29400 |
| trafico | 796.950 | 7 | 796.950 | 5 | 0 |

### Muestra de entrega vs datos en curso

El recolector sigue guardando capturas cada ~10 min, así que `data/raw/` en `main` **crece** y un `python src/silver.py` sobre el tip actual produce **más filas** que la tabla anterior. Eso no invalida la entrega: las cifras de esta sección (y del notebook) corresponden a la **muestra original** del periodo 16/11/2026 11:04 – 01/12/2026 15:41.

| Referencia | Commit | Qué fija |
|---|---|---|
| Informe + notebook de la actividad 1 | `abfeb7865f39e5e2514ead5890d80e67ada24a3d` | Documentación y salidas con las cifras de la tabla |
| Datos históricos que reproducen esas cifras | `e88d3e21fd7e17bf3eb5ade0d2236d9912fd18c8` (*Datos 2026-12-01 14:42 UTC*) | Estado de `data/raw/` al cierre de la muestra (p. ej. 1.415 archivos en `meteo_actual/`) |

**Cómo recuperar la muestra sin pisar los datos actuales** (en una carpeta aparte; no hacer checkout de esos commits sobre el working tree del recolector):

```bash
# Opción recomendada: worktree solo con el tip de código + raw histórico extraído
git worktree add /tmp/act1-muestra e88d3e21fd7e17bf3eb5ade0d2236d9912fd18c8
# O bien, desde el repo actual, volcar raw a otro directorio:
mkdir -p /tmp/act1-repro && git archive e88d3e21fd7e17bf3eb5ade0d2236d9912fd18c8 data/raw \
  | tar -x -C /tmp/act1-repro
# Copiar el código actual (src/, requirements.txt, …) a /tmp/act1-repro y ejecutar:
#   pip install -r requirements.txt && python src/silver.py
```

No usar `python src/silver.py --descargar` si el objetivo es la muestra de entrega: descarga el tip de `main` (datos en curso) y **borra** el `data/raw/` local antes de sustituirlo. Atención: si `data/raw/` **no existe**, `src/silver.py` descarga el tip automáticamente (mismo efecto que `--descargar`). Para la muestra histórica, el `data/raw/` recuperado debe estar en su sitio **antes** de ejecutar el pipeline.

## 6. Conclusiones

- **Los datos sirven para la idea:** hay disponibilidad real por estación con la resolución necesaria, tiempo y retrasos de tren, todo con acceso confirmado (CC BY 4.0) y automatizado.
- **Falta información:** episodios de lluvia (el efecto del tiempo todavía no se puede medir), más semanas de datos y el calendario de festivos.
- **Cambios de alcance:** el tráfico queda fuera del MVP; metro y autobús solo con horarios; el producto arranca con un trayecto habitual y pocas estaciones.
- **Limitaciones y sesgos:** huecos de captura (12 de más de 1 h, sobre todo los primeros días); un único punto meteorológico para toda la ciudad; muestra de días laborables de otoño, que no representa el verano ni las Fallas.
- **Siguiente paso:** mantener el recolector y revisar su cobertura cada semana; comparar más adelante baselines simples frente a modelos predictivos; cargar silver en la base de datos (actividad 2).
