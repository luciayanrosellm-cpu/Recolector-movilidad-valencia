# Actividad 1 · Python: fuentes de datos, EDA y limpieza

## 1. Idea candidata y datos necesarios

**Idea candidata:** asistente de movilidad cotidiana en Valencia, que anticipa si un trayecto habitual se verá afectado por la disponibilidad de Valenbisi, el tiempo o los retrasos de Cercanías. *(Completar: por qué se eligió a partir del feedback de la actividad 0.)*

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
| Condiciones de uso | **Pendiente de confirmar** en su web: condiciones distintas para uso comercial y no comercial. Alternativa oficial: AEMET OpenData (requiere clave gratuita) |
| Protección y privacidad | Sin datos personales |
| Frecuencia y cobertura | Observación en intervalos de 15 min (y previsión horaria de 48 h, guardada aparte). Un único punto para toda la ciudad: no recoge diferencias entre barrios |
| Granularidad | Una fila = un intervalo de 15 min. Campos: temperatura (°C), humedad (%), precipitación (mm), código de tiempo, viento y rachas (km/h) |

### Cercanías Valencia · retrasos y avisos (Renfe)

| Apartado | Detalle |
|---|---|
| Origen y acceso | Renfe, GTFS-Realtime: `gtfsrt.renfe.com/trip_updates.pb` y `alerts.pb`, sin registro. Se filtran a la zona de Valencia con los horarios oficiales (GTFS) |
| Condiciones de uso | **Pendiente de confirmar** en el portal de datos de Renfe |
| Protección y privacidad | Sin datos personales |
| Frecuencia y cobertura | Tiempo real. Líneas C1 a C6 del núcleo de Valencia |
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

Informe completo, generado por el pipeline: [`docs/evidencias/silver_antes_despues.md`](../evidencias/silver_antes_despues.md).

| Fuente | Filas antes | Columnas antes | Filas después | Columnas después | Duplicados por clave (antes) |
|---|---|---|---|---|---|
| valenbisi | 475.254 | 14 | 473.915 | 13 | 56 |
| meteo | 1.415 | 10 | 1.035 | 8 | 380 |
| renfe_retrasos | 46.332 | 6 | 46.330 | 8 | 0 |
| renfe_avisos | 29.779 | 8 | 379 | 8 | 29400 |
| trafico | 796.950 | 7 | 796.950 | 5 | 0 |

## 6. Conclusiones

- **Los datos sirven para la idea:** hay disponibilidad real por estación con la resolución necesaria, tiempo y retrasos de tren, todo con acceso confirmado y automatizado.
- **Falta información:** episodios de lluvia (el efecto del tiempo todavía no se puede medir), más semanas de datos y el calendario de festivos.
- **Cambios de alcance:** el tráfico queda fuera del MVP; metro y autobús solo con horarios.
- **Limitaciones y sesgos:** huecos de captura (12 de más de 1 h, sobre todo los primeros días); un único punto meteorológico para toda la ciudad; muestra de días laborables de otoño, que no representa el verano ni las Fallas.
- **Siguiente paso:** mantener el recolector y revisar su cobertura cada semana, confirmar las condiciones de uso pendientes y cargar silver en la base de datos (actividad 2).
